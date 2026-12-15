import asyncio

from textual.screen import Screen
from textual.widgets import Header
from textual.widgets import Footer
from textual.widgets import Static
from textual.widgets import ProgressBar
from textual import work

from cleaner.CleanerEngine import cleanSelectedCache
from ui.ReportScreen import ReportScreen
from core.CleaningResult import CleaningResult, CleaningStatus

class CleaningScreen(Screen):

    def __init__(self, selectedCaches):

        super().__init__()

        self.selectedCaches = selectedCaches

        self.total = len(selectedCaches)

        self.completed = 0

        self.results = {}

    def compose(self):

        yield Header()

        yield Static(

            "Cleaning Selected Caches...",

            id="title"

        )

        yield Static(

            "Preparing...",

            id="status"

        )

        yield ProgressBar(

            total=self.total,

            id="progress"

        )

        yield Footer()

    def on_mount(self):

        self.startCleaning()

    @work(

        exclusive=True,

        thread=False

    )

    async def startCleaning(self):

        status = self.query_one(

            "#status",

            Static

        )

        progress = self.query_one(

            "#progress",

            ProgressBar

        )

        await asyncio.sleep(0.2)

        for cache in self.selectedCaches:

            status.update(

                f"Cleaning ({self.completed + 1}/{self.total}) : {cache}"

            )

            try:

                cleanerResult = cleanSelectedCache(

                    [cache]

                )

                self.results.update(

                    cleanerResult

                )

            except Exception as error:
                # Error par bhi same result object rakhenge, taaki .status crash na ho.
                self.results[cache] = CleaningResult(
                    status=CleaningStatus.FAILED,
                    failed=1,
                    message=str(error)
                )

            progress.advance(

                1

            )

            self.completed += 1

            await asyncio.sleep(

                0.15

            )
# adding here the cleanresult partial success failed one
        success = sum(

           1 for result in self.results.values()
           if result.status==CleaningStatus.SUCCESS

        )

        partial=sum(1 for result in self.results.values()
                    if result.status==CleaningStatus.PARTIAL)



        failed = sum(1 for result in self.results.values()
                     if result.status==CleaningStatus.FAILED)

        unsupported=sum(1 for result in self.results.values()
                        if result.status==CleaningStatus.UNSUPPORTED)

        nothing=sum(1 for result in self.results.values()
                    if result.status==CleaningStatus.NOTHING_TO_CLEAN)

        status.update(
    f"Completed | Success: {success} | Partial: {partial} "
    f"| Failed: {failed} | Unsupported: {unsupported} "
    f"| Nothing to clean: {nothing}"
)

        await asyncio.sleep(

            0.8

        )

        self.app.push_screen(

            ReportScreen(

                self.results

            )

        )
