# Tracker - LibreOffice Extension with AI Editing

A LibreOffice extension that tracks text changes and provides AI-powered editing capabilities.

## Features

1. **Track Changes**: Monitor insertions (red text) and deletions (strikethrough)
2. **View Changes Summary**: See a log of all tracked changes
3. **Accept/Reject Changes**: Finalize or revert tracked changes
4. **Edit with AI**: Use Claude AI to edit your text with custom prompts

## Installation

1. Package the extension:
   - Select: `description.xml`, `Addons.xcu`, `META-INF`, `src`
   - Compress to ZIP and rename to `Tracker.oxt`

2. Install in LibreOffice:
   - Open LibreOffice Writer
   - Tools → Extension Manager
   - Click "Add" and select `Tracker.oxt`
   - Restart LibreOffice

## Usage

Access all features via **Tools → Tracker** menu:

### Basic Tracking
- **Start Tracking**: Enable change tracking (insertions in red, deletions with strikethrough)
- **Stop Tracking**: Disable tracking (changes remain visible)
- **View Changes Summary**: Display list of all changes
- **Accept All Changes**: Finalize all changes (red → black, strikethrough → removed)
- **Reject All Changes**: Revert all changes

### AI Editing

**Edit with AI** allows you to use Claude AI to edit your text:

1. Select text to edit (or leave empty to edit entire document)
2. Click **Tools → Tracker → Edit with AI**
3. Enter your editing instruction in the dialog (e.g., "Make this more professional", "Fix grammar", "Summarize this")
4. Click OK
5. AI will process and replace the text with tracked changes enabled

**Changes made by AI will appear as tracked changes:**
- New/modified text: **Red**
- Removed text: **Strikethrough**

You can then review and accept/reject the AI's changes.

## Setup for AI Features

### 1. Get Anthropic API Key

1. Sign up at [Anthropic Console](https://console.anthropic.com/)
2. Go to API Keys section
3. Create a new API key
4. Copy your API key (it starts with `sk-ant-...`)

### 2. Configure API Key in LibreOffice

1. Open LibreOffice Writer
2. Go to **Tools → Tracker → Settings (API Key)**
3. Paste your API key in the dialog
4. Click **Save**
5. Done! No restart needed.

The API key is stored in: `~/.libreoffice_tracker/config.json`

### 3. Verify Setup

1. Open a document in LibreOffice Writer
2. Type some text (e.g., "this is a test")
3. Select the text (or leave unselected to edit entire document)
4. Click **Tools → Tracker → Edit with AI**
5. Enter a prompt like "Make this more formal"
6. AI will edit your text with tracked changes

If you see an error about API key not configured, go back to step 2.

## How It Works

- **Tracking**: Uses LibreOffice's built-in `RecordChanges` feature
- **AI Editing**: Sends text to Claude API using claude-3-haiku-20240307 model
- **Change Display**: All edits appear as tracked changes for review

## Requirements

- LibreOffice 7.0 or later
- Python 3.6+ (included with LibreOffice)
- Anthropic API key (for AI features)
- Internet connection (for AI features)

## Cost

- Tracking features are **free**
- AI editing uses Anthropic's API (paid service)
- Cost depends on text length and API usage
- Typical cost: ~$0.01-0.05 per edit

## Troubleshooting

**"API key not configured" error:**
- Go to Tools → Tracker → Settings (API Key)
- Enter your API key and click Save
- Make sure you copied the complete key (starts with `sk-ant-`)

**Accept All Changes doesn't work:**
- Make sure you have LibreOffice 7.0 or later
- Check that changes are actually tracked (text should be red/strikethrough)

**Dialog doesn't appear:**
- Check LibreOffice error console
- Try reinstalling the extension

## Version

- **Version**: 1.0
- **Branch**: AI-support-prompt
- **LibreOffice**: 25.8.4.2 (tested)

## License

MIT License
