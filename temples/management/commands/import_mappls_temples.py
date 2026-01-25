"""
Management command to import temples from Mappls API and cache them in database
Usage: python manage.py import_mappls_temples
"""

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from temples.services import MapplsService
from temples.models import Temple


class Command(BaseCommand):
    help = """
    Fetch temples from Mappls Nearby API and cache them in the database.
    This is a one-time import that stores high-quality POI data for offline serving.
    Defaults to 80km radius around Tirupati (13.6288°N, 79.4192°E).
    
    Usage:
        python manage.py import_mappls_temples                    # Default: 80km radius around Tirupati
        python manage.py import_mappls_temples --radius 150       # Custom radius
        python manage.py import_mappls_temples --dry-run          # Preview without saving
    """

    def add_arguments(self, parser):
        parser.add_argument(
            "--radius",
            type=int,
            default=80,
            help="Search radius in kilometers (default: 80km around Tirupati)",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Preview import without saving to database",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        radius_km = options["radius"]
        dry_run = options["dry_run"]

        self.stdout.write(
            self.style.SUCCESS(
                f"\nStarting temple import from Mappls (Tirupati region: {radius_km}km radius)...\n"
            )
        )

        try:
            # Configure logging to show service activity
            import logging
            import sys
            logger = logging.getLogger("temples.services")
            if not logger.handlers:
                handler = logging.StreamHandler(sys.stdout)
                handler.setFormatter(logging.Formatter('%(message)s'))
                logger.addHandler(handler)
                logger.setLevel(logging.INFO)

            # Initialize Mappls service
            service = MapplsService()

            # Fetch temples from Mappls
            self.stdout.write(
                self.style.HTTP_INFO("Fetching temple data from Mappls...")
            )
            raw_temples = service.fetch_tirupati_temples(radius_km=radius_km)

            if not raw_temples:
                self.stdout.write(
                    self.style.WARNING("⚠️  No temples found from Mappls API")
                )
                return

            self.stdout.write(
                self.style.SUCCESS(f"✓ Found {len(raw_temples)} temples from Mappls")
            )

            # Process and save temples
            created_count = 0
            updated_count = 0
            skipped_count = 0

            self.stdout.write(
                self.style.HTTP_INFO(f"\nProcessing {len(raw_temples)} temples...")
            )

            for idx, raw_place in enumerate(raw_temples, 1):
                try:
                    # Extract data
                    data = service.extract_temple_data(raw_place)

                    if not data["mappls_id"] or not data["name"]:
                        skipped_count += 1
                        continue

                    # Handle generic "Temple" names
                    name = data["name"]
                    if name.lower() == "temple":
                        # Try to make it unique using locality from address
                        # Address format often: "Street, Locality, City, State, Pin"
                        parts = [p.strip() for p in data["address"].split(",")]
                        if len(parts) >= 3:
                            # Use locality (2nd to last usually city, 3rd to last locality)
                            locality = parts[-3] if len(parts) >= 3 else parts[0]
                            name = f"Temple ({locality})"
                    
                    # Ensure name is unique
                    original_name = name
                    counter = 1
                    while True:
                        try:
                            # Check if name exists for a DIFFERENT mappls_id
                            existing = Temple.objects.filter(name=name).exclude(mappls_id=data["mappls_id"]).first()
                            if existing:
                                name = f"{original_name} {counter}"
                                counter += 1
                                continue
                            
                            if dry_run:
                                self.stdout.write(
                                    f"  [{idx}] {name} "
                                    f"({data['latitude']}, {data['longitude']})"
                                )
                                created_count += 1
                                break # Done for dry run
                            
                            # Get or create temple
                            temple, created = Temple.objects.update_or_create(
                                mappls_id=data["mappls_id"],
                                defaults={
                                    "name": name,
                                    "address": data["address"],
                                    "latitude": data["latitude"],
                                    "longitude": data["longitude"],
                                },
                            )
                            break # Success
                            
                        except Exception as e:
                            # If we hit a race condition or other error, retry with new name
                            if "unique constraint" in str(e).lower():
                                name = f"{original_name} {counter}"
                                counter += 1
                            else:
                                raise e

                    if dry_run:
                         continue # Already handled in loop

                    if created:
                        created_count += 1
                        status = "✓ NEW"
                    else:
                         # For update_or_create, it's already saved.
                        updated_count += 1
                        status = "↻ UPDATED"

                        if updated_count % 10 == 0:
                            self.stdout.write(
                                f"  Processed {idx}/{len(raw_temples)} temples..."
                            )

                except Exception as e:
                    self.stdout.write(
                        self.style.WARNING(
                            f"  ⚠️  Error processing temple {idx}: {str(e)}"
                        )
                    )
                    skipped_count += 1

            # Print summary
            self.stdout.write("\n" + "=" * 60)
            self.stdout.write(self.style.SUCCESS("✅ Import Summary:"))
            self.stdout.write(f"  Created:  {created_count} new temples")
            self.stdout.write(f"  Updated:  {updated_count} existing temples")
            self.stdout.write(f"  Skipped:  {skipped_count} temples")
            self.stdout.write("=" * 60)

            if dry_run:
                self.stdout.write(
                    self.style.WARNING(
                        "\n⚠️  DRY RUN MODE: No data was saved to database"
                    )
                )
            else:
                total = created_count + updated_count
                self.stdout.write(
                    self.style.SUCCESS(
                        f"\n✓ Successfully imported {total} temples to database!\n"
                    )
                )

        except Exception as e:
            raise CommandError(self.style.ERROR(f"❌ Import failed: {str(e)}"))
