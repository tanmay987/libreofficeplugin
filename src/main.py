import uno
import unohelper
from com.sun.star.task import XJobExecutor

# Component implementation name and service name
IMPLEMENTATION_NAME = "org.example.myextension.JobExecutor"
SERVICE_NAMES = ("com.sun.star.task.JobExecutor",)


class MyJobExecutor(unohelper.Base, XJobExecutor):
    """UNO component that can be triggered from LibreOffice"""

    def __init__(self, ctx):
        self.ctx = ctx

    def trigger(self, args):
        """This method is called when the job is executed"""
        desktop = self.ctx.ServiceManager.createInstanceWithContext(
            "com.sun.star.frame.Desktop", self.ctx
        )

        doc = desktop.getCurrentComponent()
        if not doc:
            return

        # Parse the command from args
        if args == "StartTracking":
            # Enable LibreOffice's built-in change tracking
            doc.RecordChanges = True

            # Configure change tracking colors
            # Red color for insertions (RGB: 255, 0, 0)
            if hasattr(doc, 'getPropertyValue'):
                try:
                    # Show changes
                    if hasattr(doc, 'ShowChanges'):
                        doc.ShowChanges = True
                except:
                    pass

            # Show confirmation message
            text = doc.Text
            cursor = text.createTextCursor()
            cursor.gotoEnd(False)
            text.insertString(cursor, "\n[Change tracking started - Insertions will appear in red, deletions with strikethrough]\n", False)

        elif args == "StopTracking":
            # Disable change tracking but keep the changes visible
            doc.RecordChanges = False

            # Show confirmation
            text = doc.Text
            cursor = text.createTextCursor()
            cursor.gotoEnd(False)
            text.insertString(cursor, "\n[Change tracking stopped - Changes are still visible]\n", False)

        elif args == "ViewChanges":
            # Show all tracked changes
            if hasattr(doc, 'getRedlines'):
                redlines = doc.getRedlines()

                if redlines.getCount() == 0:
                    text = doc.Text
                    cursor = text.createTextCursor()
                    cursor.gotoEnd(False)
                    text.insertString(cursor, "\n[No changes tracked yet]\n", False)
                else:
                    # Build summary
                    summary = "\n=== TRACKED CHANGES SUMMARY ===\n\n"

                    for i in range(redlines.getCount()):
                        redline = redlines.getByIndex(i)
                        change_type = redline.getPropertyValue("RedlineType")
                        author = redline.getPropertyValue("RedlineAuthor") if redline.getPropertyValue("RedlineAuthor") else "Unknown"

                        # Get change type as string
                        if "Insert" in str(change_type):
                            change_str = "INSERTION"
                        elif "Delete" in str(change_type):
                            change_str = "DELETION"
                        else:
                            change_str = str(change_type)

                        summary += f"{i+1}. {change_str} by {author}\n"

                    summary += f"\n=== Total Changes: {redlines.getCount()} ===\n"

                    # Insert summary
                    text = doc.Text
                    cursor = text.createTextCursor()
                    cursor.gotoEnd(False)
                    text.insertString(cursor, summary, False)
            else:
                text = doc.Text
                cursor = text.createTextCursor()
                cursor.gotoEnd(False)
                text.insertString(cursor, "\n[No tracking data available]\n", False)

        elif args == "AcceptAll":
            # Accept all changes using UNO dispatcher
            try:
                frame = doc.CurrentController.Frame
                dispatcher = self.ctx.ServiceManager.createInstanceWithContext(
                    "com.sun.star.frame.DispatchHelper", self.ctx
                )

                # Get current number of redlines
                if hasattr(doc, 'getRedlines'):
                    count = doc.getRedlines().getCount()

                    if count == 0:
                        text = doc.Text
                        cursor = text.createTextCursor()
                        cursor.gotoEnd(False)
                        text.insertString(cursor, "\n[No changes to accept]\n", False)
                    else:
                        # Accept all changes using dispatcher
                        dispatcher.executeDispatch(frame, ".uno:AcceptAllTrackedChanges", "", 0, ())

                        text = doc.Text
                        cursor = text.createTextCursor()
                        cursor.gotoEnd(False)
                        text.insertString(cursor, f"\n[Accepted {count} change(s) - Red text is now normal, deleted text is removed]\n", False)
            except Exception as e:
                text = doc.Text
                cursor = text.createTextCursor()
                cursor.gotoEnd(False)
                text.insertString(cursor, f"\n[Error accepting changes: {str(e)}]\n", False)

        elif args == "RejectAll":
            # Reject all changes using UNO dispatcher
            try:
                frame = doc.CurrentController.Frame
                dispatcher = self.ctx.ServiceManager.createInstanceWithContext(
                    "com.sun.star.frame.DispatchHelper", self.ctx
                )

                # Get current number of redlines
                if hasattr(doc, 'getRedlines'):
                    count = doc.getRedlines().getCount()

                    if count == 0:
                        text = doc.Text
                        cursor = text.createTextCursor()
                        cursor.gotoEnd(False)
                        text.insertString(cursor, "\n[No changes to reject]\n", False)
                    else:
                        # Reject all changes using dispatcher
                        dispatcher.executeDispatch(frame, ".uno:RejectAllTrackedChanges", "", 0, ())

                        text = doc.Text
                        cursor = text.createTextCursor()
                        cursor.gotoEnd(False)
                        text.insertString(cursor, f"\n[Rejected {count} change(s) - Insertions removed, deletions restored]\n", False)
            except Exception as e:
                text = doc.Text
                cursor = text.createTextCursor()
                cursor.gotoEnd(False)
                text.insertString(cursor, f"\n[Error rejecting changes: {str(e)}]\n", False)


# UNO component registration
def createInstance(ctx):
    return MyJobExecutor(ctx)


g_ImplementationHelper = unohelper.ImplementationHelper()
g_ImplementationHelper.addImplementation(
    createInstance,
    IMPLEMENTATION_NAME,
    SERVICE_NAMES
)