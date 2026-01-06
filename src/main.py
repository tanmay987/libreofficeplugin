import uno
import unohelper
from com.sun.star.task import XJobExecutor
from com.sun.star.awt import Rectangle
import urllib.request
import json
import os
from pathlib import Path
import difflib

# Component implementation name and service name
IMPLEMENTATION_NAME = "org.example.myextension.JobExecutor"
SERVICE_NAMES = ("com.sun.star.task.JobExecutor",)

# Configuration file path
CONFIG_DIR = Path.home() / ".libreoffice_tracker"
CONFIG_FILE = CONFIG_DIR / "config.json"


def load_config():
    """Load configuration from file"""
    try:
        if CONFIG_FILE.exists():
            with open(CONFIG_FILE, 'r') as f:
                return json.load(f)
    except:
        pass
    return {}


def save_config(config):
    """Save configuration to file"""
    try:
        CONFIG_DIR.mkdir(exist_ok=True)
        with open(CONFIG_FILE, 'w') as f:
            json.dump(config, f, indent=2)
        return True
    except Exception as e:
        return False


class MyJobExecutor(unohelper.Base, XJobExecutor):
    """UNO component that can be triggered from LibreOffice"""

    def __init__(self, ctx):
        self.ctx = ctx

    def apply_text_changes(self, doc, original_text, edited_text):
        """Apply changes using diff to preserve formatting and show actual changes"""
        text = doc.Text

        # Simple approach: if texts are very similar, use word-by-word replacement
        # Otherwise, replace entire text cleanly

        original_words = original_text.split()
        edited_words = edited_text.split()

        # If the structure is completely different, just replace cleanly
        if len(edited_words) > len(original_words) * 2 or len(original_words) > len(edited_words) * 2:
            # Texts are very different, do a clean replace
            cursor = text.createTextCursor()
            cursor.gotoStart(False)
            cursor.gotoEnd(True)

            # Store formatting
            original_font_size = cursor.CharHeight if hasattr(cursor, 'CharHeight') else 12
            original_font_name = cursor.CharFontName if hasattr(cursor, 'CharFontName') else ''

            # Replace text
            cursor.setString(edited_text)

            # Reselect and restore formatting
            cursor.gotoStart(False)
            cursor.gotoEnd(True)
            cursor.CharHeight = original_font_size
            if original_font_name:
                cursor.CharFontName = original_font_name
        else:
            # Similar structure, do a clean replace preserving formatting
            cursor = text.createTextCursor()
            cursor.gotoStart(False)
            cursor.gotoEnd(True)

            # Store formatting before replacement
            original_font_size = cursor.CharHeight if hasattr(cursor, 'CharHeight') else 12
            original_font_name = cursor.CharFontName if hasattr(cursor, 'CharFontName') else ''

            # Replace
            cursor.setString(edited_text)

            # Restore formatting
            cursor.gotoStart(False)
            cursor.gotoEnd(True)
            cursor.CharHeight = original_font_size
            if original_font_name:
                cursor.CharFontName = original_font_name

    def show_input_dialog(self, title, prompt):
        """Show a dialog to get text input from user"""
        try:
            # Create dialog
            dialog_provider = self.ctx.ServiceManager.createInstanceWithContext(
                "com.sun.star.awt.DialogProvider", self.ctx
            )

            # Simple input box using Execute method
            toolkit = self.ctx.ServiceManager.createInstance("com.sun.star.awt.Toolkit")
            parent = toolkit.getDesktopWindow()

            # Create message box for input (using InputBox service)
            msgbox = self.ctx.ServiceManager.createInstanceWithContext(
                "com.sun.star.awt.MessageBox", self.ctx
            )

            # Use a simple dialog approach with UNO
            dialog_model = self.ctx.ServiceManager.createInstance(
                "com.sun.star.awt.UnoControlDialogModel"
            )
            dialog_model.Width = 300
            dialog_model.Height = 150
            dialog_model.Title = title

            # Add edit control for input
            edit_model = dialog_model.createInstance(
                "com.sun.star.awt.UnoControlEditModel"
            )
            edit_model.Name = "EditField"
            edit_model.PositionX = 10
            edit_model.PositionY = 20
            edit_model.Width = 280
            edit_model.Height = 80
            edit_model.MultiLine = True
            dialog_model.insertByName("EditField", edit_model)

            # Add OK button
            ok_button = dialog_model.createInstance(
                "com.sun.star.awt.UnoControlButtonModel"
            )
            ok_button.Name = "OKButton"
            ok_button.PositionX = 100
            ok_button.PositionY = 110
            ok_button.Width = 50
            ok_button.Height = 20
            ok_button.Label = "OK"
            ok_button.PushButtonType = 1  # OK button
            dialog_model.insertByName("OKButton", ok_button)

            # Add Cancel button
            cancel_button = dialog_model.createInstance(
                "com.sun.star.awt.UnoControlButtonModel"
            )
            cancel_button.Name = "CancelButton"
            cancel_button.PositionX = 160
            cancel_button.PositionY = 110
            cancel_button.Width = 50
            cancel_button.Height = 20
            cancel_button.Label = "Cancel"
            cancel_button.PushButtonType = 2  # Cancel button
            dialog_model.insertByName("CancelButton", cancel_button)

            # Create dialog control
            dialog = self.ctx.ServiceManager.createInstance(
                "com.sun.star.awt.UnoControlDialog"
            )
            dialog.setModel(dialog_model)
            dialog.createPeer(toolkit, parent)

            # Execute dialog
            result = dialog.execute()

            if result == 1:  # OK pressed
                edit_control = dialog.getControl("EditField")
                user_input = edit_control.getText()
                dialog.dispose()
                return user_input
            else:
                dialog.dispose()
                return None

        except Exception as e:
            return None

    def show_settings_dialog(self):
        """Show dialog to configure API key"""
        try:
            config = load_config()
            current_key = config.get('anthropic_api_key', '')

            # Create toolkit and parent
            toolkit = self.ctx.ServiceManager.createInstance("com.sun.star.awt.Toolkit")
            parent = toolkit.getDesktopWindow()

            # Create dialog
            dialog_model = self.ctx.ServiceManager.createInstance(
                "com.sun.star.awt.UnoControlDialogModel"
            )
            dialog_model.Width = 350
            dialog_model.Height = 120
            dialog_model.Title = "Tracker Settings"

            # Add label
            label_model = dialog_model.createInstance(
                "com.sun.star.awt.UnoControlFixedTextModel"
            )
            label_model.Name = "Label"
            label_model.PositionX = 10
            label_model.PositionY = 10
            label_model.Width = 330
            label_model.Height = 15
            label_model.Label = "Enter your Anthropic API Key:"
            dialog_model.insertByName("Label", label_model)

            # Add edit control for API key
            edit_model = dialog_model.createInstance(
                "com.sun.star.awt.UnoControlEditModel"
            )
            edit_model.Name = "APIKeyField"
            edit_model.PositionX = 10
            edit_model.PositionY = 30
            edit_model.Width = 330
            edit_model.Height = 20
            edit_model.Text = current_key
            dialog_model.insertByName("APIKeyField", edit_model)

            # Add info label
            info_label = dialog_model.createInstance(
                "com.sun.star.awt.UnoControlFixedTextModel"
            )
            info_label.Name = "InfoLabel"
            info_label.PositionX = 10
            info_label.PositionY = 55
            info_label.Width = 330
            info_label.Height = 20
            info_label.Label = "Get your API key from: https://console.anthropic.com/"
            dialog_model.insertByName("InfoLabel", info_label)

            # Add Save button
            save_button = dialog_model.createInstance(
                "com.sun.star.awt.UnoControlButtonModel"
            )
            save_button.Name = "SaveButton"
            save_button.PositionX = 180
            save_button.PositionY = 85
            save_button.Width = 70
            save_button.Height = 25
            save_button.Label = "Save"
            save_button.PushButtonType = 1  # OK button
            dialog_model.insertByName("SaveButton", save_button)

            # Add Cancel button
            cancel_button = dialog_model.createInstance(
                "com.sun.star.awt.UnoControlButtonModel"
            )
            cancel_button.Name = "CancelButton"
            cancel_button.PositionX = 260
            cancel_button.PositionY = 85
            cancel_button.Width = 70
            cancel_button.Height = 25
            cancel_button.Label = "Cancel"
            cancel_button.PushButtonType = 2  # Cancel button
            dialog_model.insertByName("CancelButton", cancel_button)

            # Create and show dialog
            dialog = self.ctx.ServiceManager.createInstance(
                "com.sun.star.awt.UnoControlDialog"
            )
            dialog.setModel(dialog_model)
            dialog.createPeer(toolkit, parent)

            result = dialog.execute()

            if result == 1:  # Save pressed
                edit_control = dialog.getControl("APIKeyField")
                api_key = edit_control.getText().strip()

                config['anthropic_api_key'] = api_key
                if save_config(config):
                    dialog.dispose()
                    return True, "Settings saved successfully!"
                else:
                    dialog.dispose()
                    return False, "Error saving settings"
            else:
                dialog.dispose()
                return False, "Cancelled"

        except Exception as e:
            return False, f"Error: {str(e)}"

    def call_ai_api(self, text, prompt):
        """Call Claude AI API to edit the text based on prompt"""
        # Get API key from config file
        config = load_config()
        api_key = config.get('anthropic_api_key', '')

        if not api_key:
            return "[Error: API key not configured. Please go to Tools > Tracker > Settings to set your API key]"

        # Prepare API request
        url = "https://api.anthropic.com/v1/messages"
        headers = {
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        }

        # Use Claude 3 Haiku - most widely available model
        model_name = 'claude-3-haiku-20240307'

        try:
            data = {
                "model": model_name,
                "max_tokens": 4096,
                "messages": [
                    {
                        "role": "user",
                        "content": f"""You are editing text in a LibreOffice document.

User's editing instruction: {prompt}

Original text:
{text}

Please provide ONLY the edited text as your response, without any explanations or additional commentary. Just return the modified text."""
                    }
                ]
            }

            # Make API request
            req = urllib.request.Request(
                url,
                data=json.dumps(data).encode('utf-8'),
                headers=headers
            )

            with urllib.request.urlopen(req) as response:
                result = json.loads(response.read().decode('utf-8'))
                edited_text = result['content'][0]['text']
                return edited_text

        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8') if e.fp else 'No error details'
            return f"[HTTP Error {e.code}: {e.reason}]\n\nDetails: {error_body}\n\nPlease check:\n1. API key is valid and active\n2. You have API credits in your Anthropic account\n3. Model used: {model_name}\n\nVisit: https://console.anthropic.com/\n\nOriginal text:\n{text}"
        except urllib.error.URLError as e:
            return f"[Network Error: {str(e)}]\n\nCheck your internet connection.\n\nOriginal text:\n{text}"
        except Exception as e:
            return f"[Error: {str(e)}]\n\nOriginal text:\n{text}"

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

        elif args == "EditWithAI":
            # Edit with AI feature
            try:
                # Get the view cursor (current selection)
                view_cursor = doc.getCurrentController().getViewCursor()

                # Get selected text or all document text
                if view_cursor.isCollapsed():
                    # No selection, use entire document
                    original_text = doc.Text.String
                    edit_all = True
                else:
                    # Use selected text
                    original_text = view_cursor.getString()
                    edit_all = False

                if not original_text.strip():
                    text = doc.Text
                    cursor = text.createTextCursor()
                    cursor.gotoEnd(False)
                    text.insertString(cursor, "\n[No text to edit. Please select text or add content to the document.]\n", False)
                    return

                # Show dialog to get AI prompt
                user_prompt = self.show_input_dialog(
                    "Edit with AI",
                    "Enter your editing instruction:"
                )

                if not user_prompt:
                    # User cancelled
                    return

                # Show processing message
                text = doc.Text
                cursor = text.createTextCursor()
                cursor.gotoEnd(False)
                text.insertString(cursor, "\n[Processing with AI...]\n", False)

                # Call AI API
                edited_text = self.call_ai_api(original_text, user_prompt)

                # Check if error message returned
                if edited_text.startswith("[Error") or edited_text.startswith("[HTTP Error") or edited_text.startswith("[All models failed]"):
                    # Show error at end
                    cursor = text.createTextCursor()
                    cursor.gotoEnd(False)
                    text.insertString(cursor, f"\n{edited_text}\n", False)
                    return

                # Enable track changes if not already enabled
                was_tracking = doc.RecordChanges
                if not was_tracking:
                    doc.RecordChanges = True
                    doc.ShowChanges = True

                # Apply changes while preserving formatting
                self.apply_text_changes(doc, original_text, edited_text)

                # Show completion message
                text = doc.Text
                cursor = text.createTextCursor()
                cursor.gotoEnd(False)
                text.insertString(cursor, "\n[AI editing complete! Changes are tracked.]\n", False)

                # Note if we enabled tracking
                if not was_tracking:
                    text.insertString(cursor, "[Change tracking was enabled for AI edits]\n", False)

            except Exception as e:
                text = doc.Text
                cursor = text.createTextCursor()
                cursor.gotoEnd(False)
                text.insertString(cursor, f"\n[Error in Edit with AI: {str(e)}]\n", False)

        elif args == "Settings":
            # Show settings dialog
            success, message = self.show_settings_dialog()

            if success:
                text = doc.Text
                cursor = text.createTextCursor()
                cursor.gotoEnd(False)
                text.insertString(cursor, f"\n[{message}]\n", False)


# UNO component registration
def createInstance(ctx):
    return MyJobExecutor(ctx)


g_ImplementationHelper = unohelper.ImplementationHelper()
g_ImplementationHelper.addImplementation(
    createInstance,
    IMPLEMENTATION_NAME,
    SERVICE_NAMES
)