from django.core.management.base import BaseCommand
from temples.models import Temple
from temples.services import GooglePlacesService


class Command(BaseCommand):
    help = 'Fetch temples from Google Places API and store in database'

    def add_arguments(self, parser):
        parser.add_argument(
            '--latitude',
            type=float,
            default=20.5937,
            help='Center latitude (default: India center)'
        )
        parser.add_argument(
            '--longitude',
            type=float,
            default=78.9629,
            help='Center longitude (default: India center)'
        )
        parser.add_argument(
            '--radius',
            type=int,
            default=50000,
            help='Search radius in meters (default: 50km)'
        )
        parser.add_argument(
            '--max-results',
            type=int,
            default=60,
            help='Maximum results to fetch (default: 60)'
        )
        parser.add_argument(
            '--city',
            type=str,
            help='Search by specific city (e.g., "Varanasi", "Agra")'
        )

    def handle(self, *args, **options):
        try:
            service = GooglePlacesService()
            self.stdout.write(self.style.SUCCESS('Connected to Google Places API'))
        except ValueError as e:
            self.stdout.write(self.style.ERROR(f'Error: {e}'))
            return

        latitude = options['latitude']
        longitude = options['longitude']
        radius = options['radius']
        max_results = options['max_results']
        city = options.get('city')

        # If city is specified, search by city name instead
        if city:
            self.stdout.write(f'Searching temples in {city}...')
            results = service.search_text(f"{city} temples")
            places = results.get('results', [])
        else:
            self.stdout.write(
                f'Fetching temples near {latitude}, {longitude} '
                f'(radius: {radius}m, max: {max_results})'
            )
            places = service.fetch_all_temples_nearby(
                latitude, longitude, radius, max_results
            )

        if not places:
            self.stdout.write(self.style.WARNING('No temples found'))
            return

        created_count = 0
        updated_count = 0
        skipped_count = 0

        for place in places:
            try:
                temple_data = service.extract_temple_data(place)
                
                temple, created = Temple.objects.get_or_create(
                    google_place_id=temple_data['google_place_id'],
                    defaults={
                        'name': temple_data['name'],
                        'address': temple_data['address'],
                        'latitude': temple_data['latitude'],
                        'longitude': temple_data['longitude'],
                        'google_rating': temple_data['google_rating'],
                        'google_reviews_count': temple_data['google_reviews_count'],
                        'is_verified': False,  # Admin must verify
                    }
                )
                
                if created:
                    created_count += 1
                    self.stdout.write(
                        self.style.SUCCESS(f'✓ Created: {temple.name}')
                    )
                else:
                    # Update rating and review count
                    temple.google_rating = temple_data['google_rating']
                    temple.google_reviews_count = temple_data['google_reviews_count']
                    temple.save(update_fields=['google_rating', 'google_reviews_count'])
                    updated_count += 1
                    self.stdout.write(f'  Updated: {temple.name}')
                    
            except Exception as e:
                skipped_count += 1
                self.stdout.write(
                    self.style.WARNING(f'⚠ Skipped: {str(e)}')
                )

        self.stdout.write(self.style.SUCCESS(
            f'\n📊 Summary:\n'
            f'✓ Created: {created_count}\n'
            f'✓ Updated: {updated_count}\n'
            f'⚠ Skipped: {skipped_count}\n'
            f'Total processed: {created_count + updated_count + skipped_count}'
        ))
