from django.contrib import admin
from django_atlas_search.admin import AtlasSearchAdminMixin
from .models import Genre, Artist, Song


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ['name']


@admin.register(Artist)
class ArtistAdmin(admin.ModelAdmin):
    list_display = ['name']


@admin.register(Song)
class SongAdmin(AtlasSearchAdminMixin):
    list_display = ['title', 'genre_name', 'release_date', 'number_of_views', 'duration']
    search_fields = ['title', 'genre_name', 'artist_names']
    atlas_search_fields = ['title', 'genre_name', 'artist_names']
    change_list_template = 'admin/music/song/change_list.html'
    
    @admin.display(description='Genre')
    def genre_name(self, obj):
        # genre_name is stored in the Atlas Search index
        return obj.genre_name
    
    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}
        
        # Store search timing in request for later access
        search_term = request.GET.get('q', '')
        if search_term:
            try:
                # Get the page number and other params
                page_num = int(request.GET.get('p', 1))
                list_per_page = self.list_per_page
                
                # Get filter_by and sort_by from request
                filter_by = request.GET.get('filter_by', '')
                sort_by = request.GET.get('sort_by', '')
                
                # Get results to extract timing
                results = self.get_atlas_search_results(
                    request, 
                    search_term, 
                    page_num=page_num,
                    filter_by=filter_by,
                    sort_by=sort_by,
                    list_per_page=list_per_page
                )
                search_time_ms = results.get('search_time_ms', 0)
                if search_time_ms:
                    extra_context['search_time_ms'] = search_time_ms
                    extra_context['search_time_seconds'] = search_time_ms / 1000.0
            except (Exception, ValueError):
                # If there's an error, don't show timing
                pass
        
        response = super().changelist_view(request, extra_context)
        
        # Also try to get timing from the changelist if available
        if hasattr(response, 'context_data') and response.context_data:
            changelist = response.context_data.get('cl')
            if changelist and hasattr(changelist, 'results'):
                results = changelist.results
                if isinstance(results, dict) and 'search_time_ms' in results:
                    response.context_data['search_time_ms'] = results['search_time_ms']
                    response.context_data['search_time_seconds'] = results['search_time_ms'] / 1000.0
        
        return response
