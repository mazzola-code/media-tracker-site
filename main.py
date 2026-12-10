from dataclasses import dataclass
from drafter import *
from bakery import assert_equal
from datetime import date, timedelta
import matplotlib.pyplot as plt

GENRES = [
    "fantasy",
    "romance",
    "action",
    "drama",
    "horror",
    "adventure",
    "comedy",
    "historical",
    "documentary"
]

@dataclass
class Data:
    fav_genre: str
    least_fav_genre: str
    watch_time: int
    yearly_watch_time: int
    
@dataclass
class Date:
    month: str
    day: str
    year: str

@dataclass
class Media:
    name: str
    rating: int
    date_watched: Date
    length: int
    genre: str
    
@dataclass
class State:
    watched_media: list[Media]
    watchlist: list[Media]
    data: Data
    media_rec: Media | None
    search_text: str
    search_results: list[Media]
    filter_rating: str
    filter_genre: str
    filter_sort: str
    media_name: str
    media_genre: str
    media_rating: str
    media_month: str
    media_day: str
    media_year: str
    media_length: str
    media_destination: str
   
initial_state = State(
    watched_media=[],
    watchlist=[],
    data=Data("", "", 0, 0),
    media_rec=None,
    search_text="",
    search_results=[],
    filter_rating="Any",
    filter_genre="Any",
    media_name="",
    media_genre="",
    media_rating="",
    media_month="",
    media_day="",
    media_year="",
    media_length="",
    media_destination="",
    filter_sort="Highest Rating"
)
    
@route
def index(state: State):
    """Displays the home page of the Personal Media Tracker.

Args:
    state (State): The current application state containing the
        user's watched media, watchlist, and personal data.

Returns:
    Page: The home page with navigation buttons to the watched
        media, watchlist, and data pages.
"""
    return Page(state, [
        Header("Personal Media Tracker"),
        Button("Watched Movies", "watched"),
        Button("Watch List", "watchlist"),
        Button("My Data", "data")
    ])

@route
def watched(state: State):
    """Displays the user's watched movies and television shows.

Args:
    state (State): The current application state containing
        the user's watched media.

Returns:
    Page: A page displaying the 10 highest-rated media items
        and the 10 most recently watched media items.
"""
    # Sort media by rating, highest first
    favorites = sorted(
        state.watched_media,
        key=lambda media: media.rating,
        reverse=True
    )[:10]

    # Sort media by date, newest first
    recent = sorted(
        state.watched_media,
        key=lambda media: (
            int(media.date_watched.year),
            int(media.date_watched.month),
            int(media.date_watched.day)
        ),
        reverse=True
    )[:10]

    return Page(state, [
        Header("My Watched Media"),

        Button("Search", "search"),
        Button("Add New", "add", [("media_destination", "watched")]),

        Header("Top 10 Favorite Media"),

        # Display favorite media
        *[
            Paragraph(
                media.name + " - Rating: " + str(media.rating) + "/10"
            )
            for media in favorites
        ],

        Header("10 Most Recently Watched"),

        # Display recently watched media
        *[
            Paragraph(
                media.name + " - " +
                media.date_watched.month + "/" +
                media.date_watched.day + "/" +
                media.date_watched.year
            )
            for media in recent
        ],

        Button("Home", "index")
    ])

@route
def search(state: State):
    """Displays the search page and the current search results.

Args:
    state (State): The current application state containing
        the search text and matching search results.

Returns:
    Page: The search page with a search textbox, filter button,
        and matching media results.
"""
    results = [
        Header("Results")
    ]

    for media in state.search_results:
        results.append(
            media.name + " | Rating: " + str(media.rating) +
            "/10 | Genre: " + media.genre + "\n"
        )
    if len(state.search_results) == 0:
        results.append(Paragraph("No results found."))

    return Page(state, [
        Header("Search Engine"),
        "Enter the name of a movie or TV show:",
        TextBox("search_text", state.search_text),
        Button("Search", "run_search"),
        Button("Filters", "filters"),
        *results,
        Button("Back", "watched")
    ])

@route
def run_search(state: State, search_text: str):
    """Searches the watched media collection for matching titles.

Args:
    state (State): The current application state containing
        the watched media collection and search information.
    search_text (str): The title or partial title entered by
        the user.

Returns:
    Page: The search page displaying media whose titles contain
        the entered search text.
"""
    state.search_text = search_text
    state.search_results = []

    state.filter_rating = "Any"
    state.filter_genre = "Any"

    for media in state.watched_media:
        if search_text.lower() in media.name.lower():
            state.search_results.append(media)

    return search(state)

@route
def filters(state: State):
    """Displays filtering and sorting options for search results.

Args:
    state (State): The current application state containing
        search results and the user's current filter selections.

Returns:
    Page: The filters page with options for minimum rating,
        genre, and sorting order.
"""
    genres = ["Any"] + GENRES

    for media in state.search_results:
        if media.genre not in genres:
            genres.append(media.genre)

    return Page(state, [
        Header("Filters"),

        "Minimum Rating:",
        SelectBox(
            "filter_rating",
            ["Any", "1", "2", "3", "4", "5",
             "6", "7", "8", "9", "10"],
            state.filter_rating
        ),

        "Genre:",
        SelectBox(
            "filter_genre",
            genres,
            state.filter_genre
        ),

        "Sort By:",
        SelectBox(
            "filter_sort",
            ["Highest Rating", "Lowest Rating",
             "Most Recent", "Oldest"],
            state.filter_sort
        ),

        Button("Apply Filters", "apply_filters"),
        Button("Back to Search", "search")
    ])

@route
def apply_filters(state: State, filter_rating: str,
                  filter_genre: str, filter_sort: str):
    """Filters and sorts the user's watched media based on their selections.

Args:
    state (State): The current application state containing
        the watched media collection and search information.
    filter_rating (str): The minimum rating selected by the user,
        or "Any" if no minimum rating is selected.
    filter_genre (str): The genre selected by the user,
        or "Any" if no genre restriction is selected.
    filter_sort (str): The sorting preference selected by the user.
        Options include highest rating, lowest rating,
        most recent, and oldest.

Returns:
    Page: The search page displaying the filtered and sorted
        search results.
"""

    state.filter_rating = filter_rating
    state.filter_genre = filter_genre
    state.filter_sort = filter_sort

    state.search_results = []

    for media in state.watched_media:

        if state.search_text.lower() in media.name.lower():

            if filter_rating == "Any" or media.rating >= int(filter_rating):

                if filter_genre == "Any" or media.genre.lower() == filter_genre.lower():

                    state.search_results.append(media)

    # Sort by selected option
    if filter_sort == "Highest Rating":
        state.search_results.sort(
            key=lambda media: media.rating,
            reverse=True
        )

    elif filter_sort == "Lowest Rating":
        state.search_results.sort(
            key=lambda media: media.rating
        )

    elif filter_sort == "Most Recent":
        state.search_results.sort(
            key=lambda media: (
                int(media.date_watched.year),
                int(media.date_watched.month),
                int(media.date_watched.day)
            ),
            reverse=True
        )

    elif filter_sort == "Oldest":
        state.search_results.sort(
            key=lambda media: (
                int(media.date_watched.year),
                int(media.date_watched.month),
                int(media.date_watched.day)
            )
        )

    return search(state)

def error_message(message: str):
    """
    Creates a noticeable error message for the user.

    Args:
        message (str): The error message to display.

    Returns:
        Paragraph: A paragraph displaying the error message.
    """
    return Paragraph("ERROR: " + message)


@route
def add(state: State, media_destination: str,
        date_error: str = "", month_error: str = "",
        day_error: str = "", year_error: str = ""):
    """Displays the form used to add or remove media.

Args:
    state (State): The current application state containing
        the media information and destination.
    media_destination (str): Determines whether the user is
        modifying the watched media collection or watchlist.
    date_error (str): An optional error message displayed when
        the entered watched date is invalid.
    month_error (str): An optional error message for the month input.
    day_error (str): An optional error message for the day input.
    year_error (str): An optional error message for the year input.

Returns:
    Page: The add/remove media form. Rating and date inputs are
        displayed only when the destination is the watched list.
"""

    state.media_destination = media_destination

    media_fields = [
        "Media Name:",
        TextBox("media_name"),

        "Genre:",
        SelectBox("media_genre", GENRES),

        "Length (minutes):",
        TextBox("media_length", kind="number")
    ]

    if media_destination == "watched":
        media_fields.extend([
            "Rating (out of 10):",
            TextBox("media_rating", kind="number"),

            "Month Watched:",
            TextBox("media_month", placeholder=month_error),

            "Day Watched:",
            TextBox("media_day", placeholder=day_error),

            "Year Watched:",
            TextBox("media_year", placeholder=year_error)
        ])

    if date_error != "":
        media_fields.append(error_message(date_error))

    return Page(state, [
        Header("Add / Remove Media"),
        *media_fields,

        Button("Add Media", "add_media",
               [("media_destination", state.media_destination)]),

        Button("Remove", "remove_media",
               [("media_destination", state.media_destination)]),

        Button("Back", "media_back",
               [("media_destination", state.media_destination)])
    ])


@route
def add_media(state: State, media_name: str, media_genre: str,
              media_length: str, media_destination: str,
              media_rating: str = "0", media_month: str = "",
              media_day: str = "", media_year: str = ""):
    """Validates and adds a new media item to the appropriate collection.

Args:
    state (State): The current application state containing
        the watched media and watchlist collections.
    media_name (str): The name of the movie or television show.
        Must contain at least one letter.
    media_genre (str): The genre selected for the media item.
    media_length (str): The length of the media in minutes.
        Must be a positive whole number.
    media_destination (str): Determines whether the media is
        added to the watched list or the watchlist.
    media_rating (str): The user's rating from 0 to 10.
        Only required when adding watched media.
    media_month (str): The month the media was watched.
    media_day (str): The day the media was watched.
    media_year (str): The year the media was watched.

Returns:
    Page: The add/remove media page after adding the media,
        or the form displaying an error if validation fails.
"""

    # Validate name
    has_letter = False

    for character in media_name:
        if character.isalpha():
            has_letter = True

    if not has_letter:
        return add(state, media_destination,
                   "Name must contain at least one letter.")

    # Validate length
    try:
        length = int(media_length)
    except ValueError:
        return add(state, media_destination,
                   "Length must be a number.")

    if length <= 0:
        return add(state, media_destination,
                   "Length must be greater than 0.")

    # Set default values for watchlist entries
    rating = 0
    new_date = Date("", "", "")

    # Validate watched media
    if media_destination == "watched":

        # Validate rating
        try:
            rating = int(media_rating)
        except ValueError:
            return add(state, media_destination,
                       "Rating must be a number from 0 to 10.")

        if rating < 0 or rating > 10:
            return add(state, media_destination,
                       "Rating must be between 0 and 10.")

        # Validate date
        try:
            month = int(media_month)
            day = int(media_day)
            year = int(media_year)

            watched_date = date(year, month, day)

        except ValueError:
            return add(
                state,
                media_destination,
                "Please enter a valid date.",
                "Enter a valid month (1-12).",
                "Enter a valid day for the selected month.",
                "Enter a valid year."
            )

        # Prevent future dates
        if watched_date > date.today():
            return add(state, media_destination,
                       "The watched date cannot be in the future.")

        # Create Date dataclass object
        new_date = Date(
            str(month),
            str(day),
            str(year)
        )

    # Create the Media object AFTER validation
    new_media = Media(
        media_name,
        rating,
        new_date,
        length,
        media_genre.lower()
    )

    # Add to the correct list
    if media_destination == "watched":
        state.watched_media.append(new_media)

    elif media_destination == "watchlist":
        state.watchlist.append(new_media)

    return add(state, media_destination)

@route
def remove_media(state: State, media_name: str,
                 media_genre: str, media_length: int,
                 media_destination: str, media_rating: int = 0,
                 media_month: str = "", media_day: str = "",
                 media_year: str = ""):
    """Removes a matching media item from the watched list or watchlist.

Args:
    state (State): The current application state containing
        the watched media and watchlist collections.
    media_name (str): The name of the media item to remove.
    media_genre (str): The genre of the media item to remove.
    media_length (int): The length of the media item in minutes.
    media_destination (str): Determines which collection
        the media item should be removed from.
    media_rating (int): The rating of the watched media item.
        Used when removing from the watched list.
    media_month (str): The month the media was watched.
    media_day (str): The day the media was watched.
    media_year (str): The year the media was watched.

Returns:
    Page: The add/remove media page after attempting to remove
        the matching media item.
"""

    if media_destination == "watched":
        media_list = state.watched_media
    else:
        media_list = state.watchlist

    for media in media_list:

        if media_destination == "watched":
            if (media.name.lower() == media_name.lower()
                and media.genre.lower() == media_genre.lower()
                and media.rating == media_rating
                and media.date_watched.month == media_month
                and media.date_watched.day == media_day
                and media.date_watched.year == media_year
                and media.length == media_length):

                media_list.remove(media)
                break

        else:
            if (media.name.lower() == media_name.lower()
                and media.genre.lower() == media_genre.lower()
                and media.length == media_length):

                media_list.remove(media)
                break

    return add(state, media_destination)
@route
def media_back(state: State, media_destination: str):
    """Returns the user to the appropriate media collection page.

Args:
    state (State): The current application state containing
        the watched media and watchlist collections.
    media_destination (str): Determines whether to return
        to the watched media page or the watchlist page.

Returns:
    Page: The watched media page if the destination is "watched",
        otherwise the watchlist page.
"""
    if media_destination == "watched":
        return watched(state)
    else:
        return watchlist(state)
    

@route
def watchlist(state: State):
    """Displays the user's watchlist and generates a media recommendation.

Args:
    state (State): The current application state containing
        watched media, watchlist items, and recommendation data.

Returns:
    Page: The watchlist page displaying all saved media and
        a recommendation based on the user's highest-rated genre.
"""
    # Find the 10 most recently watched pieces of media
    recent = sorted(
        state.watched_media,
        key=lambda media: (
            int(media.date_watched.year),
            int(media.date_watched.month),
            int(media.date_watched.day)
        ),
        reverse=True
    )[:10]

    # Calculate average ratings for each genre
    genre_totals = {}
    genre_counts = {}

    for media in recent:
        if media.genre not in genre_totals:
            genre_totals[media.genre] = 0
            genre_counts[media.genre] = 0

        genre_totals[media.genre] += media.rating
        genre_counts[media.genre] += 1

    # Find the user's highest-rated genre
    favorite_genre = ""

    if len(genre_totals) > 0:
        favorite_genre = max(
            genre_totals,
            key=lambda genre:
            genre_totals[genre] / genre_counts[genre]
        )

    # Find a recommendation from the watchlist
    state.media_rec = None

    for media in state.watchlist:
        if media.genre == favorite_genre:
            state.media_rec = media
            break

    # If no matching genre exists, recommend the first watchlist item
    if state.media_rec is None and len(state.watchlist) > 0:
        state.media_rec = state.watchlist[0]

    # Display the current watchlist
    watchlist_display = []

    for media in state.watchlist:
        watchlist_display.append(
            Paragraph(
                media.name + " | Genre: " + media.genre +
                " | Length: " + str(media.length) + " minutes"
            )
        )

    # Display the recommendation
    if state.media_rec is not None:
        recommendation_display = [
            Paragraph("Recommended: " + state.media_rec.name),
            Paragraph("Genre: " + state.media_rec.genre),
            Paragraph("Length: " + str(state.media_rec.length) + " minutes")
        ]
    else:
        recommendation_display = [
            Paragraph("Add some media to your watchlist to receive a recommendation!")
        ]

    return Page(state, [
        Header("My watchlist"),

        *watchlist_display,

        Button(
            "Add / Remove Media",
            "add",
            [("media_destination", "watchlist")]
        ),

        Header("Media Recommendation"),

        *recommendation_display,

        Button("Home", "index")
    ])

@route
def data(state: State):
    """Calculates and displays statistics about the user's viewing history.

Args:
    state (State): The current application state containing
        watched media and the user's stored data statistics.

Returns:
    Page: The data page displaying favorite genre, least favorite
        genre, watch time over the most recent 30 days, watch time
        over the last 365 days, and a daily watch-time graph.
"""
    today = date.today()
    thirty_days_ago = today - timedelta(days=30)
    three_hundred_sixty_five_days_ago = today - timedelta(days=364)

    # Calculate average rating for each genre
    genre_totals = {}
    genre_counts = {}

    for media in state.watched_media:
        if media.genre not in genre_totals:
            genre_totals[media.genre] = 0
            genre_counts[media.genre] = 0

        genre_totals[media.genre] += media.rating
        genre_counts[media.genre] += 1

    # Find favorite and least favorite genres
    if len(genre_totals) > 0:
        genre_averages = {}

        for genre in genre_totals:
            genre_averages[genre] = (
                genre_totals[genre] / genre_counts[genre]
            )

        state.data.fav_genre = max(
            genre_averages, key=genre_averages.get
        )

        state.data.least_fav_genre = min(
            genre_averages, key=genre_averages.get
        )
    else:
        state.data.fav_genre = "No data yet"
        state.data.least_fav_genre = "No data yet"

    # Create a dictionary containing each of the last 360 days
    daily_watch_time = {}

    for i in range(365):
        current_day = three_hundred_sixty_five_days_ago + timedelta(days=i)
        daily_watch_time[current_day] = 0

    # Add the length of each watched movie/show to its date
    for media in state.watched_media:
        watched_date = date(
            int(media.date_watched.year),
            int(media.date_watched.month),
            int(media.date_watched.day)
        )

        if watched_date in daily_watch_time:
            daily_watch_time[watched_date] += media.length

    # Calculate total watch time over the last 30 days
    state.data.watch_time = 0

    for watched_date in daily_watch_time:
        if watched_date >= thirty_days_ago:
            state.data.watch_time += daily_watch_time[watched_date]

    # Calculate total watch time over the last 360 days
    state.data.yearly_watch_time = sum(daily_watch_time.values())

    # Create graph
    graph_dates = list(daily_watch_time.keys())
    graph_minutes = []

    for watched_date in graph_dates:
        graph_minutes.append(daily_watch_time[watched_date])

    plt.figure(figsize=(10, 5))
    plt.plot(graph_dates, graph_minutes)
    plt.title("Daily Watch Time Over the Last 365 Days")
    plt.xlabel("Date")
    plt.ylabel("Watch Time (Minutes)")

    return Page(state, [
        Header("My Data"),

        Header("Favorite Genre"),
        Paragraph(state.data.fav_genre),

        Header("Least Favorite Genre"),
        Paragraph(state.data.least_fav_genre),

        Header("Watch Time - Most Recent 30 Days"),
        Paragraph(
            str(state.data.watch_time) + " minutes"
        ),

        Header("Watch Time - Last 365 Days"),
        Paragraph(
            str(state.data.yearly_watch_time) + " total minutes"
        ),
        MatPlotLibPlot(),

        Button("Home", "index")
    ])

def make_test_media(name, rating, month, day, year, length, genre):
    """Creates a Media object for use in program testing.

Args:
    name (str): The title of the sample movie or television show.
    rating (int): The sample media rating from 0 to 10.
    month (str): The month the sample media was watched.
    day (str): The day the sample media was watched.
    year (str): The year the sample media was watched.
    length (int): The length of the sample media in minutes.
    genre (str): The genre of the sample media.

Returns:
    Media: A Media object containing the supplied sample information.
"""
    return Media(
        name,
        rating,
        Date(month, day, year),
        length,
        genre
    )


def make_test_state():
    """Creates a fresh State object for use in program testing.

Args:
    None.

Returns:
    State: A new application state with empty media collections,
        default data values, and initialized input and filter fields.
"""
    return State(
        watched_media=[],
        watchlist=[],
        data=Data("", "", 0, 0),
        media_rec=None,
        search_text="",
        search_results=[],
        filter_rating="Any",
        filter_genre="Any",
        filter_sort="Highest Rating",
        media_name="",
        media_genre="",
        media_rating="",
        media_month="",
        media_day="",
        media_year="",
        media_length="",
        media_destination=""
    )

test_state = make_test_state()
assert_equal(type(index(test_state)).__name__, "Page")

test_state.watched_media.append(
    make_test_media("Avatar", 9, "1", "1", "2025", 120, "fantasy")
)
assert_equal(type(index(test_state)).__name__, "Page")

test_state.watchlist.append(
    make_test_media("Titanic", 8, "", "", "", 180, "drama")
)
assert_equal(type(index(test_state)).__name__, "Page")

test_state = make_test_state()
assert_equal(type(watched(test_state)).__name__, "Page")

test_state.watched_media.append(
    make_test_media("Avatar", 9, "1", "1", "2025", 120, "fantasy")
)
assert_equal(type(watched(test_state)).__name__, "Page")

test_state.watched_media.append(
    make_test_media("Titanic", 8, "2", "1", "2025", 180, "drama")
)
assert_equal(type(watched(test_state)).__name__, "Page")

test_state = make_test_state()
assert_equal(type(watched(test_state)).__name__, "Page")

test_state.watched_media.append(
    make_test_media("Avatar", 9, "1", "1", "2025", 120, "fantasy")
)
assert_equal(type(watched(test_state)).__name__, "Page")

test_state.watched_media.append(
    make_test_media("Titanic", 8, "2", "1", "2025", 180, "drama")
)
assert_equal(type(watched(test_state)).__name__, "Page")

test_state = make_test_state()
assert_equal(type(search(test_state)).__name__, "Page")

test_state.search_results.append(
    make_test_media("Avatar", 9, "1", "1", "2025", 120, "fantasy")
)
assert_equal(type(search(test_state)).__name__, "Page")

test_state.search_results.append(
    make_test_media("Titanic", 8, "2", "1", "2025", 180, "drama")
)
assert_equal(type(search(test_state)).__name__, "Page")

test_state = make_test_state()
test_state.watched_media = [
    make_test_media("Avatar", 9, "1", "1", "2025", 120, "fantasy"),
    make_test_media("Titanic", 8, "2", "1", "2025", 180, "drama")
]

run_search(test_state, "Avatar")
assert_equal(len(test_state.search_results), 1)

run_search(test_state, "a")
assert_equal(len(test_state.search_results), 2)

run_search(test_state, "Batman")
assert_equal(len(test_state.search_results), 0)

test_state = make_test_state()
test_state.watched_media = [
    make_test_media("Avatar", 9, "1", "1", "2025", 120, "fantasy"),
    make_test_media("Titanic", 8, "2", "1", "2025", 180, "drama")
]

run_search(test_state, "Avatar")
assert_equal(len(test_state.search_results), 1)

run_search(test_state, "a")
assert_equal(len(test_state.search_results), 2)

run_search(test_state, "Batman")
assert_equal(len(test_state.search_results), 0)

test_state = make_test_state()
assert_equal(type(filters(test_state)).__name__, "Page")

test_state.search_results.append(
    make_test_media("Avatar", 9, "1", "1", "2025", 120, "fantasy")
)
assert_equal(type(filters(test_state)).__name__, "Page")

test_state.search_results.append(
    make_test_media("Titanic", 8, "2", "1", "2025", 180, "drama")
)
assert_equal(type(filters(test_state)).__name__, "Page")

test_state = make_test_state()
test_state.watched_media = [
    make_test_media("Avatar", 9, "1", "1", "2025", 120, "fantasy"),
    make_test_media("Titanic", 8, "2", "1", "2025", 180, "drama"),
    make_test_media("Shrek", 6, "3", "1", "2025", 90, "comedy")
]

# Test minimum rating
apply_filters(test_state, "9", "Any", "Highest Rating")
assert_equal(len(test_state.search_results), 1)

# Test genre filtering
apply_filters(test_state, "Any", "drama", "Highest Rating")
assert_equal(test_state.search_results[0].name, "Titanic")

# Test lowest rating sorting
apply_filters(test_state, "Any", "Any", "Lowest Rating")
assert_equal(test_state.search_results[0].name, "Shrek")

test_state = make_test_state()
assert_equal(type(add(test_state, "watched")).__name__, "Page")

assert_equal(test_state.media_destination, "watched")

assert_equal(type(add(test_state, "watchlist")).__name__, "Page")

# Test adding to the watchlist
test_state = make_test_state()

add_media(test_state, "Avatar", "fantasy", "120", "watchlist")
assert_equal(len(test_state.watchlist), 1)

assert_equal(test_state.watchlist[0].length, 120)

# Test adding to watched media
test_state = make_test_state()

add_media(
    test_state, "Titanic", "drama", "180", "watched",
    "9", "1", "1", "2025"
)
assert_equal(len(test_state.watched_media), 1)

# Test rejecting a name without letters
test_state = make_test_state()

add_media(test_state, "12345", "fantasy", "120", "watchlist")
assert_equal(len(test_state.watchlist), 0)

# Test rejecting a non-positive length
test_state = make_test_state()

add_media(test_state, "Avatar", "fantasy", "0", "watchlist")
assert_equal(len(test_state.watchlist), 0)

# Test rejecting a rating above 10
test_state = make_test_state()

add_media(
    test_state, "Avatar", "fantasy", "120", "watched",
    "11", "1", "1", "2025"
)
assert_equal(len(test_state.watched_media), 0)

# Test removing from watchlist
test_state = make_test_state()
test_state.watchlist.append(
    make_test_media("Avatar", 0, "", "", "", 120, "fantasy")
)

remove_media(test_state, "Avatar", "fantasy", 120, "watchlist")
assert_equal(len(test_state.watchlist), 0)

# Test that a different title is not removed
test_state = make_test_state()
test_state.watchlist.append(
    make_test_media("Avatar", 0, "", "", "", 120, "fantasy")
)

remove_media(test_state, "Titanic", "drama", 180, "watchlist")
assert_equal(len(test_state.watchlist), 1)

# Test removing from watched media
test_state = make_test_state()
test_state.watched_media.append(
    make_test_media("Avatar", 9, "1", "1", "2025", 120, "fantasy")
)

remove_media(
    test_state, "Avatar", "fantasy", 120,
    "watched", 9, "1", "1", "2025"
)
assert_equal(len(test_state.watched_media), 0)

test_state = make_test_state()
assert_equal(type(media_back(test_state, "watched")).__name__, "Page")

assert_equal(type(media_back(test_state, "watchlist")).__name__, "Page")

test_state.watched_media.append(
    make_test_media("Avatar", 9, "1", "1", "2025", 120, "fantasy")
)
assert_equal(type(media_back(test_state, "watched")).__name__, "Page")

# Test an empty watchlist
test_state = make_test_state()
watchlist(test_state)
assert_equal(test_state.media_rec, None)

# Test recommending a matching genre
test_state = make_test_state()
test_state.watched_media.append(
    make_test_media("Avatar", 9, "1", "1", "2025", 120, "fantasy")
)
test_state.watchlist.append(
    make_test_media("Narnia", 0, "", "", "", 150, "fantasy")
)

watchlist(test_state)
assert_equal(test_state.media_rec.name, "Narnia")

# Test fallback recommendation
test_state = make_test_state()
test_state.watchlist.append(
    make_test_media("Titanic", 0, "", "", "", 180, "drama")
)

watchlist(test_state)
assert_equal(test_state.media_rec.name, "Titanic")

# Test empty watched list
test_state = make_test_state()
data(test_state)
assert_equal(test_state.data.fav_genre, "No data yet")

# Test favorite and least favorite genres
test_state = make_test_state()
test_state.watched_media = [
    make_test_media("Avatar", 10, "1", "1", "2025", 120, "fantasy"),
    make_test_media("Narnia", 8, "1", "2", "2025", 150, "fantasy"),
    make_test_media("Titanic", 5, "1", "3", "2025", 180, "drama")
]

data(test_state)
assert_equal(test_state.data.fav_genre, "fantasy")
assert_equal(test_state.data.least_fav_genre, "drama")

# Test watch time using today's date
today = date.today()
test_state = make_test_state()
test_state.watched_media.append(
    make_test_media(
        "Test Movie", 8,
        str(today.month), str(today.day), str(today.year),
        120, "fantasy"
    )
)

data(test_state)
assert_equal(test_state.data.watch_time, 120)


start_server(initial_state)



