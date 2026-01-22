"""
Management command to import sample temples data for development/testing
Usage: python manage.py import_sample_temples
"""

from django.core.management.base import BaseCommand
from django.db import transaction
from temples.models import Temple


SAMPLE_TEMPLES = [
    {
        "name": "Tirumala Venkateswara Temple",
        "address": "Tirumala, Tirupati, Andhra Pradesh 517503",
        "latitude": 13.6288,
        "longitude": 79.4192,
        "google_rating": 4.6,
        "google_reviews_count": 1250,
        "google_phone": "+91-877-2256262",
        "google_website": "https://www.tirumala.org/",
        "is_verified": True,
        "is_featured": True,
    },
    {
        "name": "Sri Padmavati Ammavari Temple",
        "address": "Chandragiri, Tirupati, Andhra Pradesh 517503",
        "latitude": 13.1818,
        "longitude": 79.3999,
        "google_rating": 4.4,
        "google_reviews_count": 450,
        "is_verified": True,
        "is_featured": True,
    },
    {
        "name": "Sri Kapileswara Temple",
        "address": "Tirupati, Andhra Pradesh",
        "latitude": 13.6080,
        "longitude": 79.3950,
        "google_rating": 4.2,
        "google_reviews_count": 320,
        "is_verified": True,
    },
    {
        "name": "Sri Venkatakrishna Temple",
        "address": "Renigunta, Tirupati, Andhra Pradesh",
        "latitude": 13.6333,
        "longitude": 79.8333,
        "google_rating": 4.1,
        "google_reviews_count": 180,
        "is_verified": True,
    },
    {
        "name": "Sri Chandrasekharswamy Temple",
        "address": "Chittoor, Andhra Pradesh",
        "latitude": 13.1939,
        "longitude": 79.1055,
        "google_rating": 4.3,
        "google_reviews_count": 280,
        "is_verified": True,
    },
    {
        "name": "Sri Kalahasteeswara Temple",
        "address": "Sri Kalahasti, Andhra Pradesh",
        "latitude": 13.7567,
        "longitude": 79.7331,
        "google_rating": 4.5,
        "google_reviews_count": 620,
        "is_verified": True,
    },
    {
        "name": "Sri Veeranarayana Temple",
        "address": "Hindupur, Andhra Pradesh",
        "latitude": 13.3269,
        "longitude": 79.3539,
        "google_rating": 4.2,
        "google_reviews_count": 210,
        "is_verified": True,
    },
    {
        "name": "Sri Sai Baba Temple",
        "address": "Puttaparthi, Andhra Pradesh",
        "latitude": 13.8667,
        "longitude": 78.7667,
        "google_rating": 4.4,
        "google_reviews_count": 890,
        "is_verified": True,
    },
]


class Command(BaseCommand):
    help = "Import sample temples data for development and testing"
    
    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('\n🕉️  Importing sample temples...\n')
        )
        
        created_count = 0
        updated_count = 0
        
        for temple_data in SAMPLE_TEMPLES:
            temple, created = Temple.objects.get_or_create(
                name=temple_data['name'],
                defaults=temple_data
            )
            
            if created:
                created_count += 1
                status = "✓ NEW"
            else:
                # Update existing
                for key, value in temple_data.items():
                    setattr(temple, key, value)
                temple.save()
                updated_count += 1
                status = "↻ UPDATED"
            
            self.stdout.write(f"  {status} - {temple.name}")
        
        # Print summary
        self.stdout.write('\n' + '='*60)
        self.stdout.write(self.style.SUCCESS('✅ Import Summary:'))
        self.stdout.write(f'  Created:  {created_count} temples')
        self.stdout.write(f'  Updated:  {updated_count} temples')
        self.stdout.write(f'  Total:    {created_count + updated_count} temples')
        self.stdout.write('='*60)
        self.stdout.write(
            self.style.SUCCESS('\n✓ Sample temples imported successfully!\n')
        )
