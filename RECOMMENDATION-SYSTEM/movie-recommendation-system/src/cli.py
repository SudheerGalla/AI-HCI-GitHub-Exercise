"""
Command-line interface for the Netflix recommendation system.

This interface provides a simple way to test the recommendation engine
without opening the Tkinter graphical interface.
"""

from __future__ import annotations

from pathlib import Path

from recommender import NetflixRecommender


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATASET_PATH = (
        PROJECT_ROOT
        / "data"
        / "netflix_titles_nov_2019.csv"
)


def display_summary(
        recommender: NetflixRecommender,
) -> None:
    """
    Display summary information about the Netflix dataset.
    """

    summary = recommender.get_summary()

    print("\nNetflix Recommendation System")
    print("=" * 50)

    print(
        f"Total titles: "
        f"{summary['total_titles']:,}"
    )

    print(
        f"Movies: "
        f"{summary['movies']:,}"
    )

    print(
        f"TV shows: "
        f"{summary['tv_shows']:,}"
    )

    print("=" * 50)


def request_recommendation_count() -> int:
    """
    Ask the user how many recommendations should be returned.

    Returns:
        A number between 1 and 25.
    """

    user_input = input(
        "Number of recommendations "
        "[press Enter for 10]: "
    ).strip()

    if not user_input:
        return 10

    try:
        recommendation_count = int(
            user_input
        )
    except ValueError:
        print(
            "Invalid number. "
            "The default value of 10 will be used."
        )

        return 10

    if recommendation_count < 1:
        print(
            "The minimum recommendation count is 1. "
            "The value 1 will be used."
        )

        return 1

    if recommendation_count > 25:
        print(
            "The maximum recommendation count is 25. "
            "The value 25 will be used."
        )

        return 25

    return recommendation_count


def request_content_type() -> str:
    """
    Ask whether recommendations should include movies, TV shows, or all.

    Returns:
        All, Movie, or TV Show.
    """

    print("\nRecommendation type:")
    print("1. All")
    print("2. Movie")
    print("3. TV Show")

    user_choice = input(
        "Select an option [press Enter for All]: "
    ).strip()

    type_options = {
        "": "All",
        "1": "All",
        "2": "Movie",
        "3": "TV Show",
        "all": "All",
        "movie": "Movie",
        "tv": "TV Show",
        "tv show": "TV Show",
    }

    selected_type = type_options.get(
        user_choice.casefold()
    )

    if selected_type is None:
        print(
            "Invalid selection. "
            "All content types will be included."
        )

        return "All"

    return selected_type


def display_recommendations(
        recommender: NetflixRecommender,
        title: str,
        recommendation_count: int,
        content_type: str,
) -> None:
    """
    Generate and display recommendations.
    """

    resolved_title = recommender.resolve_title(
        title
    )

    recommendations = recommender.recommend(
        title=resolved_title,
        limit=recommendation_count,
        content_type=content_type,
    )

    print(
        f'\nRecommendations for "{resolved_title}"'
    )

    print(
        f"Filter: {content_type}"
    )

    print("-" * 100)

    if not recommendations:
        print(
            "No recommendations were found "
            "for the selected filters."
        )

        return

    for rank, recommendation in enumerate(
            recommendations,
            start=1,
    ):
        print(
            f"{rank}. "
            f"{recommendation.title}"
        )

        print(
            f"   Type: "
            f"{recommendation.content_type}"
        )

        print(
            f"   Release year: "
            f"{recommendation.release_year}"
        )

        print(
            f"   Rating: "
            f"{recommendation.rating}"
        )

        print(
            f"   Duration: "
            f"{recommendation.duration}"
        )

        print(
            f"   Genres: "
            f"{recommendation.genres}"
        )

        print(
            f"   Similarity: "
            f"{recommendation.similarity_score:.1%}"
        )

        print("-" * 100)


def main() -> None:
    """
    Run the command-line recommendation application.
    """

    try:
        recommender = NetflixRecommender(
            DATASET_PATH
        )
    except Exception as error:
        print(
            "The recommendation system "
            "could not be started."
        )

        print(
            f"Error: {error}"
        )

        return

    display_summary(
        recommender
    )

    print(
        "\nEnter the name of a Netflix title."
    )

    print(
        "Type 'exit' or 'quit' to close the program."
    )

    while True:
        title_query = input(
            "\nNetflix title: "
        ).strip()

        if title_query.casefold() in {
            "exit",
            "quit",
        }:
            print(
                "\nThank you for using the "
                "Netflix Recommendation System."
            )

            break

        if not title_query:
            print(
                "Please enter a Netflix title."
            )

            continue

        recommendation_count = (
            request_recommendation_count()
        )

        content_type = (
            request_content_type()
        )

        try:
            display_recommendations(
                recommender=recommender,
                title=title_query,
                recommendation_count=(
                    recommendation_count
                ),
                content_type=content_type,
            )

        except (
                ValueError,
                LookupError,
        ) as error:
            print(
                f"\nRecommendation error: {error}"
            )

        except Exception as error:
            print(
                "\nAn unexpected error occurred."
            )

            print(
                f"Error details: {error}"
            )


if __name__ == "__main__":
    main()