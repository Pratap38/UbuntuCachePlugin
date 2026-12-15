from cleaner.BrowserClean import cleanBrowserCache
from cleaner.Thumbnailcleaner import cleanThumbnailCache
from cleaner.AptCleaner import CleanaptCheck
from cleaner.ThrashCleaner import cleanThrash
from cleaner.TempCleaner import cleanTempFiles
from core.CleaningResult import CleaningResult,CleaningStatus
from core.RecoveryLogger import RecoveryLogger


def cleanUserCache():

    print(

        "User Cache Cleaner Coming Soon"

    )

    RecoveryLogger.log(

        "User Cache Cleaner executed."

    )

    return False


cleaners = {

    "User Cache": cleanUserCache,

    "APT Cache": CleanaptCheck,

    "Temp Files": cleanTempFiles,

    "Browser Cache": cleanBrowserCache,

    "Thumbnail Cache": cleanThumbnailCache,

    "Trash": cleanThrash

}

def cleanSelectedCache(selectedCache):

    results = {}

    for cache in selectedCache:

        cleaner = cleaners.get(cache)

        if cleaner is None:
            results[cache] = CleaningResult(
                status=CleaningStatus.UNSUPPORTED,
                message="No cleaner available for this cache."
            )
            continue

        try:
            result = cleaner()

            if isinstance(result, CleaningResult):
                results[cache] = result

            elif result is True:
                results[cache] = CleaningResult(
                    status=CleaningStatus.SUCCESS,
                    message="Legacy cleaner reported success. Item count unavailable."
                )

            else:
                results[cache] = CleaningResult(
                    status=CleaningStatus.FAILED,
                    message="Cleaner did not report successful completion."
                )

            RecoveryLogger.log(
                f"{cache}: {results[cache].status.value}"
            )

        except Exception as e:

            RecoveryLogger.log(
                f"{cache} cleaning failed: {e}"
            )

            results[cache] = CleaningResult(
                status=CleaningStatus.FAILED,
                failed=1,
                message=str(e)
            )

            print(e)

    return results