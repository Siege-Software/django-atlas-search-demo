from django.db import models
from django_atlas_search.mixins import AtlasSearchModelMixin
from datetime import datetime


class Genre(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Artist(models.Model):
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name


class Song(AtlasSearchModelMixin, models.Model):
    title = models.CharField(max_length=100)
    genre = models.ForeignKey(Genre, on_delete=models.CASCADE)
    release_date = models.DateField(blank=True, null=True)
    artists = models.ManyToManyField(Artist)
    number_of_comments = models.IntegerField(default=0)
    number_of_views = models.IntegerField(default=0)
    duration = models.DurationField()
    description = models.TextField()

    def __str__(self):
        return self.title
     
    def artist_names(self):
        return list(self.artists.all().values_list('name', flat=True))
    
    @property
    def duration_seconds(self):
        """Convert duration to total seconds for Atlas Search."""
        if self.duration:
            return int(self.duration.total_seconds())
        return 0
    
    @property
    def release_date_datetime(self):
        """Convert date to datetime for Atlas Search (MongoDB requires datetime, not date)."""
        if self.release_date:
            return datetime.combine(self.release_date, datetime.min.time())
        return None


# Import here to avoid circular imports
from music.collections import SongCollection
Song.search_index_class = SongCollection
