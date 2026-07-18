"""
Graphical user interface for the Netflix recommendation system.

This application uses Tkinter to provide a desktop interface for the
content-based recommendation engine defined in recommender.py.
"""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from recommender import NetflixRecommender


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATASET_PATH = (
        PROJECT_ROOT
        / "data"
        / "netflix_titles_nov_2019.csv"
)


class NetflixRecommendationApp(tk.Tk):
    """
    Desktop interface for the Netflix recommendation system.
    """

    def __init__(self) -> None:
        """
        Initialize the application window and recommendation engine.
        """

        super().__init__()

        self.title(
            "Netflix Recommendation System"
        )

        self.geometry(
            "1100x700"
        )

        self.minsize(
            900,
            580,
        )

        try:
            self.recommender = NetflixRecommender(
                DATASET_PATH
            )
        except Exception as error:
            messagebox.showerror(
                "Startup Error",
                str(error),
            )

            self.destroy()

            raise

        self.selected_title = tk.StringVar()

        self.selected_type = tk.StringVar(
            value="All"
        )

        self.recommendation_count = tk.IntVar(
            value=10
        )

        self.status_text = tk.StringVar(
            value="Recommendation system ready."
        )

        self._configure_styles()

        self._create_widgets()

        self._load_default_title()

    def _configure_styles(self) -> None:
        """
        Configure the appearance of Tkinter widgets.
        """

        style = ttk.Style(
            self
        )

        if "clam" in style.theme_names():
            style.theme_use(
                "clam"
            )

        style.configure(
            "Title.TLabel",
            font=(
                "Arial",
                23,
                "bold",
            ),
        )

        style.configure(
            "Subtitle.TLabel",
            font=(
                "Arial",
                11,
            ),
        )

        style.configure(
            "Section.TLabelframe.Label",
            font=(
                "Arial",
                11,
                "bold",
            ),
        )

        style.configure(
            "Recommendation.Treeview",
            rowheight=30,
            font=(
                "Arial",
                10,
            ),
        )

        style.configure(
            "Recommendation.Treeview.Heading",
            font=(
                "Arial",
                10,
                "bold",
            ),
        )

        style.configure(
            "Action.TButton",
            font=(
                "Arial",
                10,
                "bold",
            ),
            padding=8,
        )

    def _create_widgets(self) -> None:
        """
        Create and position all interface components.
        """

        main_frame = ttk.Frame(
            self,
            padding=24,
        )

        main_frame.pack(
            fill="both",
            expand=True,
        )

        self._create_header(
            main_frame
        )

        self._create_input_section(
            main_frame
        )

        self._create_result_section(
            main_frame
        )

        self._create_status_bar(
            main_frame
        )

        self.bind(
            "<Return>",
            lambda event: self._generate_recommendations(),
        )

    def _create_header(
            self,
            parent: ttk.Frame,
    ) -> None:
        """
        Create the application title and dataset summary.
        """

        ttk.Label(
            parent,
            text=(
                "Netflix Recommendation System"
            ),
            style="Title.TLabel",
        ).pack(
            anchor="w"
        )

        ttk.Label(
            parent,
            text=(
                "Select a Netflix title to receive similar "
                "movie and television recommendations based on "
                "genres, cast, director, country, rating, and description."
            ),
            style="Subtitle.TLabel",
            wraplength=1000,
        ).pack(
            anchor="w",
            pady=(
                6,
                12,
            ),
        )

        summary = (
            self.recommender
            .get_summary()
        )

        summary_text = (
            f"Dataset loaded: "
            f"{summary['total_titles']:,} titles | "
            f"{summary['movies']:,} movies | "
            f"{summary['tv_shows']:,} TV shows"
        )

        ttk.Label(
            parent,
            text=summary_text,
        ).pack(
            anchor="w",
            pady=(
                0,
                16,
            ),
        )

    def _create_input_section(
            self,
            parent: ttk.Frame,
    ) -> None:
        """
        Create the title selector, filters, and buttons.
        """

        input_frame = ttk.LabelFrame(
            parent,
            text="Recommendation Input",
            style="Section.TLabelframe",
            padding=16,
        )

        input_frame.pack(
            fill="x",
        )

        ttk.Label(
            input_frame,
            text="Netflix title:",
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=(
                0,
                12,
            ),
            pady=6,
        )

        self.title_combobox = ttk.Combobox(
            input_frame,
            textvariable=self.selected_title,
            values=self.recommender.get_titles(),
            width=72,
        )

        self.title_combobox.grid(
            row=0,
            column=1,
            columnspan=3,
            sticky="ew",
            pady=6,
        )

        ttk.Label(
            input_frame,
            text="Recommendation type:",
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=(
                0,
                12,
            ),
            pady=6,
        )

        type_combobox = ttk.Combobox(
            input_frame,
            textvariable=self.selected_type,
            values=[
                "All",
                "Movie",
                "TV Show",
            ],
            state="readonly",
            width=15,
        )

        type_combobox.grid(
            row=1,
            column=1,
            sticky="w",
            pady=6,
        )

        ttk.Label(
            input_frame,
            text="Number of results:",
        ).grid(
            row=1,
            column=2,
            sticky="e",
            padx=(
                24,
                12,
            ),
            pady=6,
        )

        result_count_box = ttk.Spinbox(
            input_frame,
            from_=3,
            to=25,
            textvariable=self.recommendation_count,
            width=8,
        )

        result_count_box.grid(
            row=1,
            column=3,
            sticky="w",
            pady=6,
        )

        button_frame = ttk.Frame(
            input_frame
        )

        button_frame.grid(
            row=2,
            column=1,
            columnspan=3,
            sticky="w",
            pady=(
                12,
                2,
            ),
        )

        ttk.Button(
            button_frame,
            text="Recommend",
            style="Action.TButton",
            command=self._generate_recommendations,
        ).pack(
            side="left",
        )

        ttk.Button(
            button_frame,
            text="Clear",
            command=self._clear_results,
        ).pack(
            side="left",
            padx=(
                10,
                0,
            ),
        )

        input_frame.columnconfigure(
            1,
            weight=1,
        )

    def _create_result_section(
            self,
            parent: ttk.Frame,
    ) -> None:
        """
        Create the recommendation results table.
        """

        result_frame = ttk.LabelFrame(
            parent,
            text="Recommended Titles",
            style="Section.TLabelframe",
            padding=10,
        )

        result_frame.pack(
            fill="both",
            expand=True,
            pady=(
                18,
                12,
            ),
        )

        columns = (
            "rank",
            "title",
            "type",
            "year",
            "rating",
            "duration",
            "genres",
            "score",
        )

        self.result_table = ttk.Treeview(
            result_frame,
            columns=columns,
            show="headings",
            style="Recommendation.Treeview",
        )

        column_settings = {
            "rank": (
                "#",
                40,
                "center",
            ),
            "title": (
                "Title",
                245,
                "w",
            ),
            "type": (
                "Type",
                80,
                "center",
            ),
            "year": (
                "Year",
                65,
                "center",
            ),
            "rating": (
                "Rating",
                70,
                "center",
            ),
            "duration": (
                "Duration",
                90,
                "center",
            ),
            "genres": (
                "Genres",
                310,
                "w",
            ),
            "score": (
                "Similarity",
                90,
                "center",
            ),
        }

        for column_name in columns:
            heading, width, anchor = (
                column_settings[
                    column_name
                ]
            )

            self.result_table.heading(
                column_name,
                text=heading,
            )

            self.result_table.column(
                column_name,
                width=width,
                anchor=anchor,
            )

        vertical_scrollbar = ttk.Scrollbar(
            result_frame,
            orient="vertical",
            command=self.result_table.yview,
        )

        horizontal_scrollbar = ttk.Scrollbar(
            result_frame,
            orient="horizontal",
            command=self.result_table.xview,
        )

        self.result_table.configure(
            yscrollcommand=vertical_scrollbar.set,
            xscrollcommand=horizontal_scrollbar.set,
        )

        self.result_table.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

        vertical_scrollbar.grid(
            row=0,
            column=1,
            sticky="ns",
        )

        horizontal_scrollbar.grid(
            row=1,
            column=0,
            sticky="ew",
        )

        result_frame.rowconfigure(
            0,
            weight=1,
        )

        result_frame.columnconfigure(
            0,
            weight=1,
        )

    def _create_status_bar(
            self,
            parent: ttk.Frame,
    ) -> None:
        """
        Create the status message displayed below the table.
        """

        ttk.Label(
            parent,
            textvariable=self.status_text,
        ).pack(
            anchor="w"
        )

    def _load_default_title(self) -> None:
        """
        Select an initial title and display recommendations.
        """

        titles = (
            self.recommender
            .get_titles()
        )

        preferred_titles = [
            "Stranger Things",
            "Black Mirror",
            "The Crown",
        ]

        selected_default = None

        for preferred_title in preferred_titles:
            if preferred_title in titles:
                selected_default = preferred_title

                break

        if selected_default is None and titles:
            selected_default = titles[0]

        if selected_default:
            self.selected_title.set(
                selected_default
            )

            self._generate_recommendations()

    def _clear_results(self) -> None:
        """
        Remove all recommendations from the table.
        """

        for row_id in (
                self.result_table
                        .get_children()
        ):
            self.result_table.delete(
                row_id
            )

        self.status_text.set(
            "Recommendation results cleared."
        )

    def _generate_recommendations(self) -> None:
        """
        Generate and display recommendations based on user input.
        """

        try:
            requested_count = int(
                self.recommendation_count.get()
            )

            resolved_title = (
                self.recommender
                .resolve_title(
                    self.selected_title.get()
                )
            )

            recommendations = (
                self.recommender
                .recommend(
                    title=resolved_title,
                    limit=requested_count,
                    content_type=(
                        self.selected_type.get()
                    ),
                )
            )

        except (
                ValueError,
                LookupError,
        ) as error:
            messagebox.showwarning(
                "Recommendation Error",
                str(error),
            )

            self.status_text.set(
                str(error)
            )

            return

        except Exception as error:
            messagebox.showerror(
                "Application Error",
                str(error),
            )

            self.status_text.set(
                "An unexpected application error occurred."
            )

            return

        self.selected_title.set(
            resolved_title
        )

        self._clear_results()

        for rank, recommendation in enumerate(
                recommendations,
                start=1,
        ):
            self.result_table.insert(
                "",
                "end",
                values=(
                    rank,
                    recommendation.title,
                    recommendation.content_type,
                    recommendation.release_year,
                    recommendation.rating,
                    recommendation.duration,
                    recommendation.genres,
                    (
                        f"{recommendation.similarity_score:.1%}"
                    ),
                ),
            )

        self.status_text.set(
            f"Showing {len(recommendations)} "
            f'recommendations for "{resolved_title}".'
        )


def main() -> None:
    """
    Launch the Netflix recommendation application.
    """

    application = NetflixRecommendationApp()

    application.mainloop()


if __name__ == "__main__":
    main()