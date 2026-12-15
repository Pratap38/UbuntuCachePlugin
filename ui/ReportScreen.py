from textual.screen import Screen
from textual.widgets import Header
from textual.widgets import Footer
from textual.widgets import Static
from textual.widgets import Button
from textual.containers import Vertical

from core.RecommendationEngine import RecommendationEngine
from core.AutoDetection import AutoDetectionEngine
from core.ConfigManager import ConfigManager
from core.CleaningResult import CleaningStatus

from Scanner.parallelScan import ParallelScan


class ReportScreen(Screen):

    def __init__(self, results):

        super().__init__()

        self.results = results

        self.config = ConfigManager()

    def compose(self):

        success = 0
        failed = 0
        partial = 0
        nothing = 0
        unsupported = 0

        report = ""

        report += "Ubuntu Cache Cleaner\n"
        report += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        report += "Cleaning Report\n"
        report += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"

        # Pehle True/False tha; ab actual result se har outcome alag dikhayenge.
        for cache, result in self.results.items():
            # Eligible cache successfully clean hua.
            if result.status == CleaningStatus.SUCCESS:
                status_text = "✓ SUCCESS"
                success += 1
            # Kuch items clean hue, lekin kuch fail ya skip hue.
            elif result.status == CleaningStatus.PARTIAL:
                status_text = "⚠ PARTIAL"
                partial += 1
            # Kuch eligible nahi mila; ise successful deletion nahi bolenge.
            elif result.status == CleaningStatus.NOTHING_TO_CLEAN:
                status_text = "– NOTHING TO CLEAN"
                nothing += 1
            # Cleaner abhi implemented ya supported nahi hai.
            elif result.status == CleaningStatus.UNSUPPORTED:
                status_text = "⚠ UNSUPPORTED"
                unsupported += 1
            else:
                status_text = "✗ FAILED"
                failed += 1

            # Existing report layout mein outcome aur uska reason dikhayenge.
            report += f"{cache}: {status_text}\n"
            report += f"Details: {result.message}\n"

        report += "\n"

        report += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"

        report += "Cleaning Summary\n\n"

        report += f"Success : {success}\n"

        report += f"Failed  : {failed}\n"
        report += f"Partial : {partial}\n"
        report += f"Nothing to clean : {nothing}\n"
        report += f"Unsupported : {unsupported}\n"

        report += "\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"

        scanResults = ParallelScan()

        # --------------------------------------------------
        # Recommendation Engine
        # --------------------------------------------------

        if self.config.get("showRecommendation"):

            report += "\nRecommendations\n\n"

            try:

                recommendationEngine = RecommendationEngine()

                recommendations = recommendationEngine.analyze(

                    scanResults

                )

                if recommendations:

                    for item in recommendations:

                        report += (

                            f"✓ "

                            f"{item['title']} "

                            f"[{item['level']}] : "

                            f"{item['message']}\n"

                        )

                else:

                    report += "✓ No recommendations available.\n"

            except Exception as e:

                report += (

                    f"Recommendation Error : "

                    f"{e}\n"

                )

        # --------------------------------------------------
        # Auto Detection
        # --------------------------------------------------

        if self.config.get("showAutoDetection"):

            report += "\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"

            report += "\nAuto Detection\n\n"

            try:

                detectionEngine = AutoDetectionEngine()

                # Use analyze() if you renamed it.
                # If not, replace analyze with analazye.
                warnings = detectionEngine.analazye(

                    scanResults

                )

                if warnings:

                    for item in warnings:

                        report += (

                            f"⚠ "

                            f"{item['title']} "

                            f"[{item['level']}] : "

                            f"{item['message']}\n"

                        )

                else:

                    report += "✓ No issues detected.\n"

            except Exception as e:

                report += (

                    f"Auto Detection Error : "

                    f"{e}\n"

                )

        yield Header()

        yield Vertical(

            Static(

                report,

                id="report"

            ),

            Button(

                "Back To Menu",

                id="back"

            )

        )

        yield Footer()

    def on_button_pressed(self, event):

        if event.button.id == "back":

            self.app.pop_screen()

            self.app.pop_screen()
