"""
Automated tests for the Netflix recommendation engine.
"""

from pathlib import Path
import sys

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]

SOURCE_DIRECTORY = (
        PROJECT_ROOT
        / "src"
)

sys.path.insert(
    0,
    str(SOURCE_DIRECTORY),
)

from recommender import NetflixRecommender


DATASET_PATH = (
        PROJECT_ROOT
        / "data"
        / "netflix_titles_nov_2019.csv"
)


@pytest.fixture(scope="module")
def recommender() -> NetflixRecommender:
    """
    Create one recommendation engine for all tests.
    """

    return NetflixRecommender(
        DATASET_PATH
    )


def test_dataset_file_exists() -> None:
    """
    Confirm that the Netflix dataset exists.
    """

    assert DATASET_PATH.exists()


def test_dataset_loads(
        recommender: NetflixRecommender,
) -> None:
    """
    Confirm that the dataset loads successfully.
    """

    assert len(recommender.data) > 5000


def test_dataset_has_combined_features(
        recommender: NetflixRecommender,
) -> None:
    """
    Confirm that the content profile was created.
    """

    assert (
            "combined_features"
            in recommender.data.columns
    )


def test_dataset_summary(
        recommender: NetflixRecommender,
) -> None:
    """
    Confirm that dataset summary values are valid.
    """

    summary = recommender.get_summary()

    assert summary["total_titles"] > 0
    assert summary["movies"] > 0
    assert summary["tv_shows"] > 0

    assert (
            summary["movies"]
            + summary["tv_shows"]
            == summary["total_titles"]
    )


def test_get_all_titles(
        recommender: NetflixRecommender,
) -> None:
    """
    Confirm that all available titles can be retrieved.
    """

    titles = recommender.get_titles()

    assert len(titles) > 5000
    assert titles == sorted(
        titles,
        key=str.casefold,
    )


def test_get_movie_titles(
        recommender: NetflixRecommender,
) -> None:
    """
    Confirm that movie titles can be filtered.
    """

    movie_titles = recommender.get_titles(
        "Movie"
    )

    assert len(movie_titles) > 0


def test_get_tv_show_titles(
        recommender: NetflixRecommender,
) -> None:
    """
    Confirm that TV show titles can be filtered.
    """

    tv_show_titles = recommender.get_titles(
        "TV Show"
    )

    assert len(tv_show_titles) > 0


def test_exact_title_resolution(
        recommender: NetflixRecommender,
) -> None:
    """
    Confirm that an exact title is resolved correctly.
    """

    resolved_title = (
        recommender.resolve_title(
            "Stranger Things"
        )
    )

    assert (
            resolved_title
            == "Stranger Things"
    )


def test_case_insensitive_title_resolution(
        recommender: NetflixRecommender,
) -> None:
    """
    Confirm that title search is case insensitive.
    """

    resolved_title = (
        recommender.resolve_title(
            "stranger things"
        )
    )

    assert (
            resolved_title
            == "Stranger Things"
    )


def test_fuzzy_title_resolution(
        recommender: NetflixRecommender,
) -> None:
    """
    Confirm that a minor spelling error can be corrected.
    """

    resolved_title = (
        recommender.resolve_title(
            "Stranger Thing"
        )
    )

    assert (
            resolved_title
            == "Stranger Things"
    )


def test_empty_title_raises_error(
        recommender: NetflixRecommender,
) -> None:
    """
    Confirm that an empty title raises an error.
    """

    with pytest.raises(
            ValueError
    ):
        recommender.resolve_title(
            ""
        )


def test_invalid_title_raises_error(
        recommender: NetflixRecommender,
) -> None:
    """
    Confirm that an unrelated title raises an error.
    """

    with pytest.raises(
            LookupError
    ):
        recommender.resolve_title(
            "zzzzzzzzzzzzzzzzzzzz"
        )


def test_recommendation_count(
        recommender: NetflixRecommender,
) -> None:
    """
    Confirm that the requested number of results is returned.
    """

    results = recommender.recommend(
        title="Stranger Things",
        limit=5,
    )

    assert len(results) == 5


def test_selected_title_is_excluded(
        recommender: NetflixRecommender,
) -> None:
    """
    Confirm that the selected title is not recommended to itself.
    """

    results = recommender.recommend(
        title="Stranger Things",
        limit=10,
    )

    recommended_titles = [
        result.title
        for result in results
    ]

    assert (
            "Stranger Things"
            not in recommended_titles
    )


def test_similarity_scores_are_valid(
        recommender: NetflixRecommender,
) -> None:
    """
    Confirm that similarity values are between zero and one.
    """

    results = recommender.recommend(
        title="Stranger Things",
        limit=10,
    )

    for result in results:
        assert (
                0.0
                <= result.similarity_score
                <= 1.0
        )


def test_similarity_scores_are_ranked(
        recommender: NetflixRecommender,
) -> None:
    """
    Confirm that recommendations are sorted from highest to lowest.
    """

    results = recommender.recommend(
        title="Stranger Things",
        limit=10,
    )

    scores = [
        result.similarity_score
        for result in results
    ]

    assert scores == sorted(
        scores,
        reverse=True,
    )


def test_movie_filter(
        recommender: NetflixRecommender,
) -> None:
    """
    Confirm that the Movie filter returns only movies.
    """

    results = recommender.recommend(
        title="Stranger Things",
        limit=5,
        content_type="Movie",
    )

    assert len(results) == 5

    assert all(
        result.content_type == "Movie"
        for result in results
    )


def test_tv_show_filter(
        recommender: NetflixRecommender,
) -> None:
    """
    Confirm that the TV Show filter returns only TV shows.
    """

    results = recommender.recommend(
        title="Stranger Things",
        limit=5,
        content_type="TV Show",
    )

    assert len(results) == 5

    assert all(
        result.content_type == "TV Show"
        for result in results
    )


def test_invalid_recommendation_limit(
        recommender: NetflixRecommender,
) -> None:
    """
    Confirm that an invalid result limit raises an error.
    """

    with pytest.raises(
            ValueError
    ):
        recommender.recommend(
            title="Stranger Things",
            limit=0,
        )


def test_excessive_recommendation_limit(
        recommender: NetflixRecommender,
) -> None:
    """
    Confirm that limits greater than 25 are rejected.
    """

    with pytest.raises(
            ValueError
    ):
        recommender.recommend(
            title="Stranger Things",
            limit=26,
        )


def test_invalid_content_type(
        recommender: NetflixRecommender,
) -> None:
    """
    Confirm that invalid content filters are rejected.
    """

    with pytest.raises(
            ValueError
    ):
        recommender.recommend(
            title="Stranger Things",
            limit=5,
            content_type="Document",
        )