"""
Netflix Content-Based Recommendation System.

This module loads the Netflix titles dataset, cleans the data, creates
TF-IDF feature vectors, calculates cosine similarity, and returns
recommendations for movies and television shows.
"""

from __future__ import annotations

from dataclasses import dataclass
from difflib import get_close_matches
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel


@dataclass(frozen=True)
class Recommendation:
    """
    Represents one recommendation returned by the system.
    """

    title: str
    content_type: str
    release_year: int
    rating: str
    duration: str
    genres: str
    similarity_score: float


class NetflixRecommender:
    """
    Content-based recommender for Netflix movies and television shows.

    The system uses the following fields:

    - Type
    - Genres
    - Director
    - Cast
    - Country
    - Rating
    - Description

    These fields are combined into a text profile for each title. TF-IDF
    converts the profiles into numerical vectors, and cosine similarity
    identifies titles with similar characteristics.
    """

    REQUIRED_COLUMNS = {
        "show_id",
        "title",
        "director",
        "cast",
        "country",
        "date_added",
        "release_year",
        "rating",
        "duration",
        "listed_in",
        "description",
        "type",
    }

    def __init__(self, dataset_path: str | Path) -> None:
        """
        Initialize the recommendation system.

        Args:
            dataset_path:
                Path to netflix_titles_nov_2019.csv.
        """

        self.dataset_path = Path(dataset_path)

        self.data = self._load_and_prepare_data()

        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            lowercase=True,
            ngram_range=(1, 2),
            min_df=1,
            max_features=40_000,
        )

        self.feature_matrix = self.vectorizer.fit_transform(
            self.data["combined_features"]
        )

        # TF-IDF vectors are normalized, so linear_kernel provides
        # cosine-similarity values efficiently.
        self.similarity_matrix = linear_kernel(
            self.feature_matrix,
            self.feature_matrix,
        )

        self._title_to_indices: dict[str, list[int]] = {}

        for index, title in enumerate(self.data["title"]):
            normalized_title = title.casefold()

            self._title_to_indices.setdefault(
                normalized_title,
                [],
            ).append(index)

    def _load_and_prepare_data(self) -> pd.DataFrame:
        """
        Load, validate, clean, and prepare the Netflix dataset.

        Returns:
            Cleaned DataFrame with a combined_features column.

        Raises:
            FileNotFoundError:
                If the dataset cannot be found.

            ValueError:
                If the dataset is empty or missing expected columns.
        """

        if not self.dataset_path.exists():
            raise FileNotFoundError(
                "Netflix dataset was not found at:\n"
                f"{self.dataset_path.resolve()}"
            )

        try:
            data = pd.read_csv(
                self.dataset_path,
                encoding="utf-8",
            )
        except UnicodeDecodeError:
            data = pd.read_csv(
                self.dataset_path,
                encoding="latin-1",
            )
        except pd.errors.EmptyDataError as error:
            raise ValueError(
                "The Netflix dataset is empty."
            ) from error
        except pd.errors.ParserError as error:
            raise ValueError(
                "The Netflix dataset could not be parsed."
            ) from error

        data.columns = (
            data.columns
            .str.strip()
            .str.lower()
        )

        missing_columns = self.REQUIRED_COLUMNS.difference(
            data.columns
        )

        if missing_columns:
            missing_text = ", ".join(
                sorted(missing_columns)
            )

            raise ValueError(
                "The dataset is missing required columns: "
                f"{missing_text}"
            )

        data = data.copy()

        data["title"] = (
            data["title"]
            .fillna("")
            .astype(str)
            .str.strip()
        )

        data = data[
            data["title"] != ""
            ]

        text_columns = [
            "director",
            "cast",
            "country",
            "date_added",
            "rating",
            "duration",
            "listed_in",
            "description",
            "type",
        ]

        for column in text_columns:
            data[column] = (
                data[column]
                .fillna("")
                .astype(str)
                .str.strip()
            )

        data["release_year"] = pd.to_numeric(
            data["release_year"],
            errors="coerce",
        ).fillna(0).astype(int)

        data = data.drop_duplicates(
            subset=[
                "title",
                "type",
                "release_year",
            ],
            keep="first",
        )

        data["combined_features"] = data.apply(
            self._combine_features,
            axis=1,
        )

        data = data[
            data["combined_features"].str.strip() != ""
            ]

        return data.reset_index(drop=True)

    @staticmethod
    def _normalize_text(value: str) -> str:
        """
        Normalize text before creating TF-IDF features.

        Args:
            value:
                Text value from the dataset.

        Returns:
            Normalized lowercase string.
        """

        return (
            str(value)
            .lower()
            .replace(",", " ")
            .replace("&", " and ")
            .replace("-", " ")
            .replace("/", " ")
            .strip()
        )

    def _combine_features(
            self,
            row: pd.Series,
    ) -> str:
        """
        Combine relevant dataset fields into one content profile.

        Genres and directors are repeated to give them slightly more
        importance during similarity calculation.
        """

        content_type = self._normalize_text(
            row["type"]
        )

        genres = self._normalize_text(
            row["listed_in"]
        )

        director = self._normalize_text(
            row["director"]
        )

        cast = self._normalize_text(
            row["cast"]
        )

        country = self._normalize_text(
            row["country"]
        )

        rating = self._normalize_text(
            row["rating"]
        )

        description = self._normalize_text(
            row["description"]
        )

        features = [
            content_type,
            content_type,
            genres,
            genres,
            genres,
            director,
            director,
            cast,
            country,
            rating,
            description,
        ]

        return " ".join(
            feature
            for feature in features
            if feature
        )

    def get_summary(self) -> dict[str, int]:
        """
        Return summary statistics for the loaded dataset.

        Returns:
            Dictionary containing total titles, movies, and TV shows.
        """

        normalized_types = (
            self.data["type"]
            .str.casefold()
        )

        return {
            "total_titles": len(self.data),
            "movies": int(
                (
                        normalized_types == "movie"
                ).sum()
            ),
            "tv_shows": int(
                (
                        normalized_types == "tv show"
                ).sum()
            ),
        }

    def get_titles(
            self,
            content_type: str = "All",
    ) -> list[str]:
        """
        Return available Netflix titles.

        Args:
            content_type:
                All, Movie, or TV Show.

        Returns:
            Alphabetically sorted list of unique titles.
        """

        filtered_data = self._filter_by_type(
            self.data,
            content_type,
        )

        titles = (
            filtered_data["title"]
            .drop_duplicates()
            .tolist()
        )

        return sorted(
            titles,
            key=str.casefold,
        )

    @staticmethod
    def _filter_by_type(
            data: pd.DataFrame,
            content_type: str,
    ) -> pd.DataFrame:
        """
        Filter a DataFrame by Netflix content type.
        """

        selected_type = (
            content_type
            .strip()
            .casefold()
        )

        if selected_type in {
            "",
            "all",
        }:
            return data

        if selected_type not in {
            "movie",
            "tv show",
        }:
            raise ValueError(
                "Content type must be All, Movie, or TV Show."
            )

        return data[
            data["type"].str.casefold()
            == selected_type
            ]

    def resolve_title(
            self,
            title_query: str,
    ) -> str:
        """
        Resolve an exact or slightly misspelled title.

        Args:
            title_query:
                Title entered by the user.

        Returns:
            Correct title from the dataset.

        Raises:
            ValueError:
                If the title is empty.

            LookupError:
                If no close title match is found.
        """

        cleaned_query = title_query.strip()

        if not cleaned_query:
            raise ValueError(
                "Please enter or select a Netflix title."
            )

        exact_matches = self._title_to_indices.get(
            cleaned_query.casefold()
        )

        if exact_matches:
            return str(
                self.data.iloc[
                    exact_matches[0]
                ]["title"]
            )

        title_lookup = {
            title.casefold(): title
            for title in (
                self.data["title"]
                .drop_duplicates()
                .tolist()
            )
        }

        close_matches = get_close_matches(
            cleaned_query.casefold(),
            list(title_lookup.keys()),
            n=1,
            cutoff=0.55,
        )

        if not close_matches:
            raise LookupError(
                f'No close match was found for "{cleaned_query}". '
                "Please select a title from the available list."
            )

        matched_key = close_matches[0]

        return title_lookup[matched_key]

    def recommend(
            self,
            title: str,
            limit: int = 10,
            content_type: str = "All",
    ) -> list[Recommendation]:
        """
        Recommend titles similar to a selected Netflix title.

        Args:
            title:
                Selected movie or television show.

            limit:
                Number of recommendations to return.

            content_type:
                All, Movie, or TV Show.

        Returns:
            Ranked list of Recommendation objects.
        """

        if limit < 1:
            raise ValueError(
                "The recommendation limit must be at least 1."
            )

        if limit > 25:
            raise ValueError(
                "The recommendation limit cannot exceed 25."
            )

        requested_type = (
            content_type
            .strip()
            .casefold()
        )

        if requested_type not in {
            "",
            "all",
            "movie",
            "tv show",
        }:
            raise ValueError(
                "Content type must be All, Movie, or TV Show."
            )

        resolved_title = self.resolve_title(
            title
        )

        selected_index = self._title_to_indices[
            resolved_title.casefold()
        ][0]

        similarity_scores = list(
            enumerate(
                self.similarity_matrix[
                    selected_index
                ]
            )
        )

        similarity_scores.sort(
            key=lambda result: result[1],
            reverse=True,
        )

        recommendations: list[
            Recommendation
        ] = []

        for index, similarity_score in similarity_scores:
            if index == selected_index:
                continue

            row = self.data.iloc[index]

            row_type = (
                str(row["type"])
                .casefold()
            )

            if requested_type not in {
                "",
                "all",
            }:
                if row_type != requested_type:
                    continue

            recommendation = Recommendation(
                title=str(
                    row["title"]
                ),
                content_type=str(
                    row["type"]
                ),
                release_year=int(
                    row["release_year"]
                ),
                rating=(
                        str(row["rating"])
                        or "Not available"
                ),
                duration=(
                        str(row["duration"])
                        or "Not available"
                ),
                genres=(
                        str(row["listed_in"])
                        or "Not available"
                ),
                similarity_score=round(
                    float(similarity_score),
                    4,
                ),
            )

            recommendations.append(
                recommendation
            )

            if len(recommendations) == limit:
                break

        return recommendations


def run_sample() -> None:
    """
    Run a simple console test of the recommendation engine.
    """

    project_root = (
        Path(__file__)
        .resolve()
        .parents[1]
    )

    dataset_path = (
            project_root
            / "data"
            / "netflix_titles_nov_2019.csv"
    )

    recommender = NetflixRecommender(
        dataset_path
    )

    summary = recommender.get_summary()

    print(
        "Netflix dataset loaded successfully."
    )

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

    sample_title = (
        recommender.get_titles()[0]
    )

    print(
        f"\nRecommendations for: "
        f"{sample_title}"
    )

    results = recommender.recommend(
        sample_title,
        limit=5,
    )

    for rank, item in enumerate(
            results,
            start=1,
    ):
        print(
            f"{rank}. "
            f"{item.title} "
            f"({item.release_year}) | "
            f"{item.content_type} | "
            f"{item.similarity_score:.1%}"
        )


if __name__ == "__main__":
    run_sample()