from django_atlas_search.collections import AtlasSearchIndex, Synonym
from django_atlas_search import fields


# Define synonym as an instance of the Synonym dataclass
HipHopSynonym = Synonym(
    name='hip-hop-synonyms',
    synonyms=['hip-hop', 'rap'],
    collection='synonymous_terms'  # MongoDB collection for synonym data
)


class SongCollection(AtlasSearchIndex):
    # Required: database and collection configuration
    database_name = "my_database"
    collection_name = "songs"
    index_name = "song_search_index"
    
    # At least one of the indexed fields has to be provided as one of the `query_by_fields`. Must be a CharField
    query_by_fields = 'title,artist_names,genre_name'
    
    # Django model ID - explicitly indexed (django-atlas-search also auto-adds _id field)
    # The _id field is automatically added by django-atlas-search and maps to Django's 'id' field
    id = fields.AtlasSearchIntegerField(searchable=False)  # Django model primary key
    
    title = fields.AtlasSearchCharField()
    genre_name = fields.AtlasSearchCharField(value='genre.name')
    genre_id = fields.AtlasSearchIntegerField()
    release_date = fields.AtlasSearchDateTimeField(value='release_date_datetime', optional=True)
    artist_names = fields.AtlasSearchArrayField(base_field=fields.AtlasSearchCharField(), value='artist_names')
    number_of_comments = fields.AtlasSearchIntegerField(searchable=False, optional=True)
    number_of_views = fields.AtlasSearchIntegerField(searchable=False, optional=True)
    duration = fields.AtlasSearchIntegerField(value='duration_seconds')  # Duration stored as seconds
    
    synonyms = [HipHopSynonym]

