from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
import random
from faker import Faker

from music.models import Genre, Artist, Song


class Command(BaseCommand):
    help = 'Generates and loads fake data: 10 genres, 100 artists, and 1000 songs'

    def add_arguments(self, parser):
        parser.add_argument(
            '--genres',
            type=int,
            default=10,
            help='Number of genres to create (default: 10)',
        )
        parser.add_argument(
            '--artists',
            type=int,
            default=100,
            help='Number of artists to create (default: 100)',
        )
        parser.add_argument(
            '--songs',
            type=int,
            default=1000,
            help='Number of songs to create (default: 1000)',
        )

    def handle(self, *args, **options):
        fake = Faker()
        Faker.seed(0)  # For reproducible results
        
        num_genres = options['genres']
        num_artists = options['artists']
        num_songs = options['songs']

        self.stdout.write(self.style.SUCCESS('Starting to generate fake data...'))
        
        # Check existing counts
        existing_genre_count = Genre.objects.count()
        existing_artist_count = Artist.objects.count()
        existing_song_count = Song.objects.count()
        
        self.stdout.write(f'\nExisting records:')
        self.stdout.write(f'  - Genres: {existing_genre_count}')
        self.stdout.write(f'  - Artists: {existing_artist_count}')
        self.stdout.write(f'  - Songs: {existing_song_count}')

        # Generate Genres
        existing_genres = list(Genre.objects.all())
        existing_genre_names = {g.name for g in existing_genres}
        genres_needed = max(0, num_genres - len(existing_genres))
        
        if genres_needed > 0:
            self.stdout.write(f'\nCreating {genres_needed} new genres (target: {num_genres}, existing: {len(existing_genres)})...')
            new_genres = []
            genre_names = existing_genre_names.copy()
            
            # Use some real genre names mixed with fake ones
            real_genres = ['Rock', 'Pop', 'Hip-Hop', 'Jazz', 'Classical', 'Electronic', 'Country', 'R&B', 'Reggae', 'Blues']
            
            created_count = 0
            for genre_name in real_genres:
                if created_count >= genres_needed:
                    break
                if genre_name not in genre_names:
                    new_genres.append(Genre(name=genre_name))
                    genre_names.add(genre_name)
                    created_count += 1
            
            # Fill remaining with fake genre names
            while created_count < genres_needed:
                name = fake.word().capitalize()
                while name in genre_names:
                    name = fake.word().capitalize()
                genre_names.add(name)
                new_genres.append(Genre(name=name))
                created_count += 1
            
            Genre.objects.bulk_create(new_genres, ignore_conflicts=True)
            self.stdout.write(self.style.SUCCESS(f'✓ Created {len(new_genres)} new genres'))
        else:
            self.stdout.write(f'\n✓ Sufficient genres exist ({len(existing_genres)} >= {num_genres})')
        
        created_genres = list(Genre.objects.all())
        self.stdout.write(f'Total genres: {len(created_genres)}')

        # Generate Artists
        existing_artists = list(Artist.objects.all())
        existing_artist_names = {a.name for a in existing_artists}
        artists_needed = max(0, num_artists - len(existing_artists))
        
        if artists_needed > 0:
            self.stdout.write(f'\nCreating {artists_needed} new artists (target: {num_artists}, existing: {len(existing_artists)})...')
            new_artists = []
            artist_names = existing_artist_names.copy()
            
            for _ in range(artists_needed):
                # Generate artist names (can be solo artists or bands)
                if random.choice([True, False]):
                    name = f"{fake.first_name()} {fake.last_name()}"
                else:
                    name = f"{fake.word().capitalize()} {fake.word().capitalize()}"
                
                while name in artist_names:
                    if random.choice([True, False]):
                        name = f"{fake.first_name()} {fake.last_name()}"
                    else:
                        name = f"{fake.word().capitalize()} {fake.word().capitalize()}"
                
                artist_names.add(name)
                new_artists.append(Artist(name=name))
            
            Artist.objects.bulk_create(new_artists, ignore_conflicts=True)
            self.stdout.write(self.style.SUCCESS(f'✓ Created {len(new_artists)} new artists'))
        else:
            self.stdout.write(f'\n✓ Sufficient artists exist ({len(existing_artists)} >= {num_artists})')
        
        created_artists = list(Artist.objects.all())
        self.stdout.write(f'Total artists: {len(created_artists)}')

        # Generate Songs
        existing_song_count = Song.objects.count()
        songs_needed = max(0, num_songs - existing_song_count)
        new_songs = []  # Initialize to avoid NameError
        
        if songs_needed > 0:
            self.stdout.write(f'\nCreating {songs_needed} new songs (target: {num_songs}, existing: {existing_song_count})...')
            new_songs = []
            
            # Generate songs in batches for better performance
            batch_size = 100
            
            for i in range(0, songs_needed, batch_size):
                batch_songs = []
                current_batch_size = min(batch_size, songs_needed - i)
                
                for _ in range(current_batch_size):
                    # Random genre from existing genres
                    genre = random.choice(created_genres)
                    
                    # Random release date (within last 50 years)
                    days_ago = random.randint(0, 50 * 365)
                    release_date = timezone.now().date() - timedelta(days=days_ago)
                    
                    # Random duration (1 to 10 minutes)
                    duration_seconds = random.randint(60, 600)
                    duration = timedelta(seconds=duration_seconds)
                    
                    # Random views and comments
                    number_of_views = random.randint(0, 1000000)
                    number_of_comments = random.randint(0, 10000)
                    
                    # Generate song title
                    title = fake.sentence(nb_words=3).rstrip('.').title()[:100]
                    
                    # Generate description
                    description = fake.text(max_nb_chars=500)
                    
                    song = Song(
                        title=title,
                        genre=genre,
                        release_date=release_date,
                        number_of_views=number_of_views,
                        number_of_comments=number_of_comments,
                        duration=duration,
                        description=description,
                    )
                    batch_songs.append(song)
                
                # Bulk create songs
                created_batch = Song.objects.bulk_create(batch_songs)
                new_songs.extend(created_batch)
                
                # Assign random artists to each song (1-3 artists per song)
                for song in created_batch:
                    num_artists_for_song = random.randint(1, 3)
                    song_artists = random.sample(created_artists, min(num_artists_for_song, len(created_artists)))
                    song.artists.set(song_artists)
                
                self.stdout.write(f'  Created batch {i // batch_size + 1} ({len(created_batch)} songs)')

            self.stdout.write(self.style.SUCCESS(f'✓ Created {len(new_songs)} new songs'))
        else:
            self.stdout.write(f'\n✓ Sufficient songs exist ({existing_song_count} >= {num_songs})')
        
        total_songs = Song.objects.count()
        self.stdout.write(f'Total songs: {total_songs}')

        # Update Atlas Search index
        if songs_needed > 0:
            self.stdout.write('\nUpdating Atlas Search index...')
            from django_atlas_search.utils import bulk_update_atlas_records
            
            # Only update newly created songs if we created any
            if new_songs:
                song_qs = Song.objects.filter(id__in=[s.id for s in new_songs]).order_by('id')
                bulk_update_atlas_records(song_qs, batch_size=1024)
                self.stdout.write(self.style.SUCCESS('✓ Atlas Search index updated with new songs'))
            else:
                # Update all songs if no new ones were created (shouldn't happen, but just in case)
                song_qs = Song.objects.all().order_by('id')
                bulk_update_atlas_records(song_qs, batch_size=1024)
                self.stdout.write(self.style.SUCCESS('✓ Atlas Search index updated'))
        else:
            self.stdout.write('\nSkipping Atlas Search index update (no new songs created)')

        self.stdout.write(self.style.SUCCESS('\n✓ Successfully completed fake data generation!'))
        self.stdout.write(f'\nFinal counts:')
        self.stdout.write(f'  - Genres: {len(created_genres)} (target: {num_genres})')
        self.stdout.write(f'  - Artists: {len(created_artists)} (target: {num_artists})')
        self.stdout.write(f'  - Songs: {total_songs} (target: {num_songs})')

