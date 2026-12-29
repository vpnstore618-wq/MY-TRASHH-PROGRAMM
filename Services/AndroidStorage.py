from jnius import autoclass
from android import activity


Intent = autoclass("android.content.Intent")
PythonActivity = autoclass(
    "org.kivy.android.PythonActivity"
)


class AndroidStorage:

    REQUEST_CODE = 7854

    def __init__(self):
        self.callback = None

        activity.bind(
            on_activity_result=self.on_activity_result
        )

    def choose_folder(self, callback):
        self.callback = callback

        intent = Intent(
            Intent.ACTION_OPEN_DOCUMENT_TREE
        )

        intent.addFlags(
            Intent.FLAG_GRANT_READ_URI_PERMISSION
            | Intent.FLAG_GRANT_WRITE_URI_PERMISSION
            | Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION
        )

        PythonActivity.mActivity.startActivityForResult(
            intent,
            self.REQUEST_CODE
        )

    def on_activity_result(
        self,
        request_code,
        result_code,
        intent
    ):
        if request_code != self.REQUEST_CODE:
            return

        if intent is None:
            return

        uri = intent.getData()

        if uri is None:
            return

        try:
            flags = intent.getFlags()

            permission = (
                flags
                & Intent.FLAG_GRANT_READ_URI_PERMISSION
            )

            PythonActivity.mActivity.getContentResolver().takePersistableUriPermission(
                uri,
                permission
            )

            if self.callback:
                self.callback(uri.toString())

        except Exception as error:
            print("SAF error:", error)
