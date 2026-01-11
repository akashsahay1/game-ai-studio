# 📁 Document Upload Feature for Story Summary

## Overview

Users can now upload their complete story documents directly into the AI Game Studio! This feature allows you to use existing story documents (Word or PDF) instead of typing them manually.

## Supported File Formats

- **Word Documents (.docx)**: Modern Word format
- **PDF Files (.pdf)**: Adobe PDF documents

## How to Use

### Step 1: Click Upload Button

In the **New Game** screen, you'll see a new button below the Story Summary text field:

```
📁 Upload Story Document (.docx, .pdf)
```

### Step 2: Select Your Document

Click the button and a file browser will open. Navigate to your story document and select it.

Supported files:
- `my_story.docx` ✅
- `game_narrative.pdf` ✅
- `my_story.doc` ❌ (Legacy Word format not supported - convert to .docx first)

### Step 3: Document Parsed Automatically

The system will:
1. Show a loading message: "📖 Loading document..."
2. Parse the text from your document
3. Populate the Story Summary field with extracted text
4. Show a confirmation: "Successfully loaded story from: [filename]"

### Step 4: Review and Optionally Enhance

After uploading:
- Review the extracted text in the Story Summary field
- Use AI enhancement buttons if needed:
  - ✨ Expand - Make it more detailed
  - 🎭 Characters - Add deeper characters
  - 🎲 Twist - Add a plot twist
  - ✍️ Polish - Professional writing polish

### Step 5: Generate Your Game

Click "🎮 Generate Game" and the studio will use your uploaded story!

## Example Workflow

**Scenario**: You have a 5-page Word document with your game story

1. **Write Story in Word**:
   ```
   Title: The Lost Temple

   Dr. Elena Reyes, a brilliant archaeologist, receives a cryptic message
   from her missing mentor, Professor Marcus Webb. The message leads her
   to an uncharted jungle temple in Central America...

   [5 more pages of detailed narrative]
   ```

2. **Upload to AI Game Studio**:
   - Click "📁 Upload Story Document"
   - Select `lost_temple_story.docx`
   - Wait 1-2 seconds for parsing

3. **Review Extracted Text**:
   - Story appears in the text field
   - All paragraphs preserved
   - Clean formatting

4. **Optional Enhancement**:
   - Story is already detailed, so maybe just click "✍️ Polish"
   - AI improves writing quality while keeping your plot

5. **Generate Game**:
   - Click "🎮 Generate Game"
   - AI uses your complete, polished story to create a professional 3D game!

## Technical Details

### Document Parsing

**Word Documents (.docx)**:
- Uses `python-docx` library
- Extracts all paragraphs
- Preserves paragraph breaks (double newline between paragraphs)
- Skips empty paragraphs automatically

**PDF Files (.pdf)**:
- Uses `PyPDF2` library
- Extracts text from all pages
- Joins pages with double newline
- Cleans up common PDF artifacts (null bytes, excessive whitespace)

### Error Handling

If upload fails, you'll see an error message explaining:
- Unsupported file format → Use .docx or .pdf
- File corrupted → Check file integrity
- Parsing error → File might have special encoding

### Character Limits

- No hard limit on story length
- Recommended: 500-5000 words (1-10 pages)
- Very long stories (10,000+ words) may take longer to process with AI enhancement

## Tips for Best Results

### Story Document Preparation

1. **Clean Formatting**:
   - Remove excessive formatting
   - Use simple paragraphs
   - Avoid complex tables or images

2. **Story Structure**:
   - Include clear beginning, middle, end
   - Describe protagonist and motivation
   - Outline key locations and enemies
   - Mention the twist or climax

3. **Game-Focused Writing**:
   - Think about gameplay while writing
   - Mention locations (these become game levels)
   - Describe weapons/items (AI adds them to game)
   - Include action sequences (AI creates gameplay moments)

### Example Good Story Document

```markdown
# The Lost Temple - Game Story

## Protagonist
Dr. Elena Reyes, 32, brilliant but haunted by her mentor's disappearance.
She's armed with a weathered pistol and flashlight, venturing into the
unknown jungle temple.

## Setting
The temple has 11 interconnected chambers:
1. Entrance Hall - Crumbling stone pillars
2. Light Reflection Puzzle - Ancient mirrors
3. Enemy Ambush - Temple guards attack
...

## Plot
Elena discovers journal entries from Professor Webb revealing a dark
secret about the temple's true purpose...

## Twist Ending
Webb isn't missing - he's been dead for 20 years. The messages were a
trap set by the temple itself to lure new victims...
```

## Benefits of Document Upload

✅ **Save Time**: Don't retype your existing stories
✅ **Better Stories**: Use your favorite writing tools (Word, Google Docs)
✅ **Collaboration**: Multiple writers can work on story in Word, then upload
✅ **Version Control**: Keep story drafts in Word with track changes
✅ **Professional Writing**: Use spell check, grammar tools before uploading

## Future Enhancements

Planned features:
- **Legacy Word (.doc)** support via pypandoc
- **Google Docs** direct integration
- **Multiple file formats**: .txt, .rtf, .odt
- **Scrivener** project import
- **Story templates** to download and fill in
- **Track changes** detection (use latest version only)

---

**Status**: ✅ Implemented and ready to use!
**Required Libraries**: python-docx, PyPDF2 (auto-installed)
**Cost**: $0 (free feature)
