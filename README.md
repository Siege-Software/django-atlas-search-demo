# Django Atlas Search Demo

A Django application demonstrating the integration of [django-atlas-search](https://github.com/Siege-Software/django-atlas-search) for fast search functionality powered by MongoDB Atlas Search.

## Overview

This project implements a music catalog application with the following models:
- **Genre**: Music genres
- **Artist**: Music artists
- **Song**: Songs with relationships to genres and artists

The application uses Atlas Search to provide fast, full-text search capabilities in the Django admin interface.

## Features

- Full-text search powered by MongoDB Atlas Search
- Live search in Django admin
- Synonym support (e.g., "hip-hop" and "rap" are treated as equivalent)
- Optimized admin list views using Atlas Search index

## Prerequisites

- Python >= 3.11
- Django >= 5.2.8
- **MongoDB Atlas cluster** (Atlas Search only works with MongoDB Atlas cloud, NOT local MongoDB)
- Atlas Search enabled on your MongoDB Atlas cluster
- django-atlas-search package installed
- Faker package (for generating fake data)

> **⚠️ Important**: Atlas Search requires a MongoDB Atlas (cloud) connection. Local MongoDB instances are not supported. You can create a free MongoDB Atlas cluster at [cloud.mongodb.com](https://cloud.mongodb.com/).

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

   Or install individually:
```bash
pip install django-atlas-search Faker python-decouple
```

2. Set up environment variables:
   - Copy `.env.example` to `.env`:
     ```bash
     cp .env.example .env
     ```
   - Edit `.env` and add your MongoDB Atlas connection string:
     ```
     ATLAS_CONNECTION_SECRET_STRING=mongodb+srv://<username>:<password>@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
     ```

3. Set up MongoDB Atlas:
   - Create a free cluster at [cloud.mongodb.com](https://cloud.mongodb.com/)
   - Enable Atlas Search on your cluster (follow [this guide](https://www.mongodb.com/docs/atlas/atlas-search/create-index/))
   - Create a database user in Database Access
   - Add your IP address in Network Access (or use `0.0.0.0/0` for development)
   - Get your connection string from the "Connect" button on your cluster
   - Add the connection string to your `.env` file (created in step 2)
   
   > **Note**: Replace `<username>`, `<password>`, and the cluster URL with your actual MongoDB Atlas credentials in the `.env` file.

4. Run migrations:
```bash
python manage.py makemigrations
python manage.py migrate
```

5. Create Atlas Search collections:
```bash
python manage.py updatecollections
```

6. (Optional) Generate fake data for testing:
```bash
python manage.py generate_fake_data
```

   This will create:
   - 10 genres
   - 100 artists
   - 1000 songs
   - Automatically update the Atlas Search index

   You can customize the amounts:
```bash
python manage.py generate_fake_data --genres 20 --artists 200 --songs 2000
```

7. (Optional) Bulk index existing data manually:
```python
from django_atlas_search.utils import bulk_update_atlas_records
from music.models import Song

model_qs = Song.objects.all().order_by('id')
bulk_update_atlas_records(model_qs, batch_size=1024)
```

## Project Structure

```
django_atlas_search_demo/
├── django_atlas_search_demo/
│   ├── settings.py          # Django settings with Atlas Search config
│   └── urls.py
├── music/
│   ├── models.py            # Genre, Artist, Song models
│   ├── collections.py       # SongCollection with Atlas Search fields
│   ├── admin.py            # Admin configuration with AtlasSearchAdminMixin
│   ├── views.py
│   └── management/
│       └── commands/
│           └── generate_fake_data.py  # Management command for generating test data
└── manage.py
```

## Models

### Genre
Simple model representing music genres.

### Artist
Model representing music artists.

### Song
Main model with the following fields:
- `title`: Song title
- `genre`: ForeignKey to Genre
- `release_date`: Optional release date
- `artists`: ManyToMany relationship with Artist
- `number_of_comments`: Integer field
- `number_of_views`: Integer field
- `duration`: Duration field
- `description`: Text field

The Song model uses `AtlasSearchModelMixin` to enable automatic synchronization with Atlas Search.

## Atlas Search Collection

The `SongCollection` in `music/collections.py` defines the search index with:
- **Searchable fields**: `title`, `artist_names`, `genre_name`
- **Display fields**: `number_of_comments`, `number_of_views` (non-searchable)
- **Synonyms**: Hip-hop and rap are treated as equivalent search terms

## Usage

### Django Admin

Access the admin interface at `/admin/` to:
- View and manage songs, artists, and genres
- Use live search powered by Atlas Search
- Benefit from fast list views using the Atlas Search index

### Programmatic Search

You can use Atlas Search programmatically:

```python
from django_atlas_search.utils import atlas_search
from music.models import Song

def search_songs(request):
    search_term = request.GET.get("q", None)
    songs = Song.objects.all()

    if search_term:
        search_index_class = Song.search_index_class
        results = atlas_search(
            database_name=search_index_class.database_name,
            collection_name=search_index_class.collection_name,
            index_name=search_index_class.index_name,
            q=search_term,
            query_by=search_index_class.query_by_fields,
            page=1,
            per_page=20
        )
        ids = [result["document"]["id"] for result in results["hits"]]
        songs = songs.filter(id__in=ids)

    return songs
```

## Updating Collections

When you modify the collection schema (add/remove fields or synonyms), run:

```bash
python manage.py updatecollections
```

> **Note**: Atlas Search doesn't support in-place index updates. This command will drop and recreate the index when changes are detected.

## Synonyms

The project includes a synonym example where "hip-hop" and "rap" are treated as equivalent search terms. To add more synonyms, create new `Synonym` classes in `collections.py` and add them to the `synonyms` list in `SongCollection`.

## Troubleshooting

### Error: "Atlas Search operations require a MongoDB Atlas connection"

If you see this error:
```
pymongo.errors.OperationFailure: Atlas Search operations require a MongoDB Atlas connection. 
Please ensure your ATLAS_CONNECTION_SECRET_STRING points to a MongoDB Atlas cluster, not a local MongoDB instance
```

**Solution**: This error occurs because you're trying to use a local MongoDB instance. Atlas Search only works with MongoDB Atlas (cloud service).

1. Make sure you have a MongoDB Atlas cluster (create one at [cloud.mongodb.com](https://cloud.mongodb.com/))
2. Ensure Atlas Search is enabled on your cluster
3. Update your `ATLAS_CONNECTION_SECRET_STRING` in `settings.py` to use your Atlas connection string (format: `mongodb+srv://...`)
4. Verify your connection string includes your username and password
5. Make sure your IP address is whitelisted in Network Access settings

## License

This is a demo project. Refer to the [django-atlas-search](https://github.com/Siege-Software/django-atlas-search) license for the library license.

## References

- [django-atlas-search Documentation](https://github.com/Siege-Software/django-atlas-search)
- [MongoDB Atlas Search Documentation](https://www.mongodb.com/docs/atlas/atlas-search/)

