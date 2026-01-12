"""
MovieListExtension - Extension for managing a movie list in TouchDesigner

Usage example:
    movie_list = op('movie_list_comp').ext.MovieListExtension
    movie_list.AddMovie("Inception", "2010", "Action")
    movie_list.LoadFromDAT(op('table_movies'))
    print(movie_list.MovieCount)
"""

from TDStoreTools import StorageManager
import TDFunctions as TDF


class MovieListExtension:
    """
    Extension for managing a list of movies (title, year, genre, etc.).
    Accessible via: op('yourComp').ext.MovieListExtension
    """

    def __init__(self, ownerComp):
        self.ownerComp = ownerComp

        # Stored properties (persisted across project saves/re-initialization)
        stored_items = [
            {
                'name': 'movies',           # list of dicts: [{'title':..., 'year':..., 'genre':..., 'rating':...}]
                'default': [],
                'readOnly': False,
                'property': True,
                'dependable': True,
            },
            {
                'name': 'last_updated',     # timestamp of last update
                'default': None,
                'readOnly': False,
                'property': True,
            },
        ]
        # Enable storage
        self.stored = StorageManager(self, ownerComp, stored_items)

        # Internal attributes (not promoted)
        self._movie_count = 0

        # Example promoted property using TDF helper (optional)
        TDF.createProperty(self, 'MyCustomProp', value=0, dependable=True, readOnly=False)

    # --------------------------------------------------
    # Promoted Properties (accessible directly: op('comp').MovieCount)
    # --------------------------------------------------
    @property
    def MovieCount(self):
        """Current number of movies in the list (promoted)"""
        return len(self.movies)

    @property
    def LastUpdated(self):
        """Timestamp of the last list update (promoted)"""
        return self.last_updated

    # --------------------------------------------------
    # Public Methods
    # --------------------------------------------------
    def AddMovie(self, title: str, year: str = "", genre: str = "", rating: float = 0.0):
        """Add a single movie to the list"""
        new_movie = {
            'title': title.strip(),
            'year': year.strip(),
            'genre': genre.strip(),
            'rating': rating
        }
        # Immutable update to trigger dependencies properly
        self.movies = self.movies + [new_movie]
        self.last_updated = tdu.time()  # TouchDesigner timestamp
        self._movie_count = len(self.movies)
        print(f"Added movie: {title}")

    def ClearMovies(self):
        """Clear the entire movie list"""
        self.movies = []
        self.last_updated = None
        self._movie_count = 0
        print("Movie list cleared.")

    def LoadFromDAT(self, dat_op: 'DAT'):
        """
        Load movie list from a DAT table.
        Expected columns: title, year, genre, rating (header row is skipped)
        """
        if not dat_op:
            self.ownerComp.appendScriptError("DAT operator not found!")
            return

        self.movies = []
        for row in range(1, dat_op.numRows):  # skip header row
            title = dat_op[row, 'title'].val.strip() if 'title' in dat_op.colNames else ""
            year = dat_op[row, 'year'].val.strip() if 'year' in dat_op.colNames else ""
            genre = dat_op[row, 'genre'].val.strip() if 'genre' in dat_op.colNames else ""
            rating_str = dat_op[row, 'rating'].val if 'rating' in dat_op.colNames else "0.0"

            try:
                rating = float(rating_str)
            except ValueError:
                rating = 0.0

            if title:  # skip empty rows
                self.AddMovie(title, year, genre, rating)

        print(f"Loaded {len(self.movies)} movies from DAT.")

    def FilterByGenre(self, genre: str) -> list:
        """Return list of movies matching the given genre (case insensitive)"""
        genre = genre.lower()
        return [m for m in self.movies if m['genre'].lower() == genre]

    def PromotedFunction(self, value):
        """
        Example promoted method - can be called directly from outside:
        op('comp').PromotedFunction(5)
        """
        print(f"Promoted function called with value: {value}")
        return value * 2

    # --------------------------------------------------
    # Debug / Utility Methods
    # --------------------------------------------------
    def __repr__(self):
        return f"<MovieListExtension: {self.MovieCount} movies loaded>"

    def DebugInfo(self):
        """Print useful debug information to the Textport"""
        print(f"MovieListExtension - Owner: {self.ownerComp}")
        print(f"Total movies: {self.MovieCount}")
        print(f"Last updated: {self.LastUpdated}")