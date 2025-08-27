# Google Translate Document Translator (Jupyter Widgets Version)

import os
from google.cloud import translate_v2 as translate
import ipywidgets as widgets
from IPython.display import display, clear_output

# Step 1: Authenticate with Google Cloud
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = r"C:\\Users\\camer\\OneDrive\\Desktop\\DocTrans\\document-translation-461320-42722f99d31b.json"

# Step 2: Create the Translate API client
translate_client = translate.Client()

# Step 3: Load language map from file
language_map = {}
with open("language_abbrevs.txt", "r", encoding="utf-8") as lang_file:
    for line in lang_file:
        if '=' in line:
            abbrev, lang = line.strip().split(' = ')
            language_map[lang.lower()] = abbrev.strip()

# Step 4: Create UI widgets
lang_input = widgets.Text(description="Language:", placeholder="e.g. French")
file_upload = widgets.FileUpload(accept='.txt', multiple=False)
translate_button = widgets.Button(description="Translate", button_style='success')
output_area = widgets.Output()

display(lang_input, file_upload, translate_button, output_area)

# Step 5: Translation logic

def translate_file(change):
    with output_area:
        clear_output()

        if not file_upload.value:
            print("Please upload a .txt file.")
            return

        # Determine uploaded file content regardless of value type
        value = file_upload.value
        try:
            # Modern ipywidgets: dict of filename -> info
            entry = next(iter(value.values()))
            content_bytes = entry['content']
        except Exception:
            # Older ipywidgets: tuple/list of structs
            entry = value[0]
            if isinstance(entry, dict):
                content_bytes = entry['content']
            else:
                content_bytes = entry.content

        content = bytes(content_bytes).decode('utf-8')

        # Validate and map target language
        user_lang = lang_input.value.strip().lower()
        if user_lang not in language_map:
            print("Language not recognized. Please enter a valid name (e.g. Spanish).")
            return
        target_language = language_map[user_lang]

        # Split into paragraphs using double newlines
        import re
        paragraphs = re.split(r'\n\s*\n', content)


        translated_paragraphs = []
        for para in paragraphs:
            if para.strip():
                translated = translate_client.translate(para.strip(), target_language=target_language)["translatedText"]
                translated_paragraphs.append(translated.replace('\n', ' '))
            else:
                translated_paragraphs.append("")  # Preserve blank paragraphs

        # Save translated output
        with open("translated_output.txt", "w", encoding="utf-8") as f:
            f.write("\n\n".join(translated_paragraphs))

        print("\n\n".join(translated_paragraphs))

translate_button.on_click(translate_file)
