from flask import Flask, request, render_template
import re
import spacy

app = Flask(__name__)

# Load NLP model
try:
    nlp = spacy.load("en_core_web_sm")
except:
    import os
    os.system("python -m spacy download en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

# ------------------ CONFIGURATION ------------------
EMAIL_REGEX = r'\b[\w\.-]+@[\w\.-]+\.\w+\b'
PHONE_REGEX = r'\b\d{10}\b|\(\d{3}\)\s\d{3}-\d{4}'
DATE_REGEX = r'\b\d{1,4}[-/\.]\d{1,2}[-/\.]\d{2,4}\b'
CARD_REGEX = r'\b(\d{4})[ -]?(\d{4})[ -]?(\d{4})[ -]?(\d{4})\b'
US_STATES = {"Illinois", "Texas", "California", "Florida", "New York", "Washington"}

def get_token(entity, mapping, label):
    if label not in mapping:
        mapping[label] = {}
    if entity not in mapping[label]:
        count = len(mapping[label]) + 1
        mapping[label][entity] = f"[{label}_{count}]"
    return mapping[label][entity]

def scrub_text(text, profile):
    mapping = {}
    hits = []
    doc = nlp(text)
    
    # 1. DETECTION PHASE
    for ent in doc.ents:
        label = ent.label_
        
        # GRAMMAR: "Jordan visited..." (Subject) = Person
        if label == "GPE" and doc[ent.start].dep_ == "nsubj":
            label = "PERSON"

        if label == "PERSON":
            hits.append({'start': ent.start_char, 'end': ent.end_char, 'label': 'USER', 'text': ent.text})
        elif label == "GPE":
            if profile == "general":
                hits.append({'start': ent.start_char, 'end': ent.end_char, 'label': 'LOCATION', 'text': ent.text})
            elif profile == "medical" and ent.text not in US_STATES:
                hits.append({'start': ent.start_char, 'end': ent.end_char, 'label': 'LOCATION', 'text': ent.text})
        elif label == "DATE" and profile == "medical":
            # Guard: Only treat as date if it doesn't look like a long Card/ID
            if len(re.findall(r'\d', ent.text)) < 12:
                hits.append({'start': ent.start_char, 'end': ent.end_char, 'label': 'DATE_HIT', 'text': ent.text})

    # Regex detections
    for m in re.finditer(EMAIL_REGEX, text):
        hits.append({'start': m.start(), 'end': m.end(), 'label': 'EMAIL', 'text': m.group()})

    if profile == "banking":
        for m in re.finditer(CARD_REGEX, text):
            hits.append({'start': m.start(), 'end': m.end(), 'label': 'CARD', 'text': m.group()})

    elif profile == "medical":
        age_pattern = r'\b(9[0-9]|[1-9]\d{2,})\s*(?:years?\s*old|age|yrs?)\b'
        for m in re.finditer(age_pattern, text, flags=re.IGNORECASE):
            hits.append({'start': m.start(), 'end': m.end(), 'label': 'AGE_90', 'text': m.group()})
        for m in re.finditer(DATE_REGEX, text):
            # Guard: Regex dates shouldn't be 12+ digits (Credit Cards)
            if len(re.findall(r'\d', m.group())) < 12:
                hits.append({'start': m.start(), 'end': m.end(), 'label': 'DATE_HIT', 'text': m.group()})

    elif profile == "general":
        for m in re.finditer(PHONE_REGEX, text):
            hits.append({'start': m.start(), 'end': m.end(), 'label': 'PHONE', 'text': m.group()})

    # 2. RESOLVE OVERLAPS
    def get_priority(label):
        prio = {"AGE_90": 0, "USER": 1, "EMAIL": 2, "CARD": 3, "LOCATION": 4, "DATE_HIT": 5}
        return prio.get(label, 9)

    hits.sort(key=lambda x: (x['start'], -x['end'], get_priority(x['label'])))
    
    final_hits = []
    last_end = -1
    for h in hits:
        if h['start'] >= last_end:
            final_hits.append(h)
            last_end = h['end']

    # 3. PRE-MAPPING (Forward)
    final_hits.sort(key=lambda x: x['start'])
    for h in final_hits:
        if h['label'] in ["USER", "LOCATION", "EMAIL", "PHONE"]:
            get_token(h['text'], mapping, h['label'])

    # 4. REPLACEMENT (Backward)
    final_hits.sort(key=lambda x: x['start'], reverse=True)
    scrubbed = text
    for h in final_hits:
        start, end, label, original = h['start'], h['end'], h['label'], h['text']
        
        if label == "AGE_90":
            replacement = "[AGE_90+]"
        elif label == "DATE_HIT" and profile == "medical":
            if any(word in original.lower() for word in ["year", "age", "old", "yr"]):
                continue 
            year_match = re.search(r'\b(19|20)\d{2}\b', original)
            replacement = f"[{year_match.group()}]" if year_match else "[DATE]"
        elif label == "CARD" and profile == "banking":
            replacement = re.sub(CARD_REGEX, r'\1-XXXX-XXXX-\4', original)
        elif label in ["USER", "LOCATION", "EMAIL", "PHONE"]:
            replacement = get_token(original, mapping, label)
        else:
            continue
            
        scrubbed = scrubbed[:start] + replacement + scrubbed[end:]

    return scrubbed

# --- ROUTES ---
@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")

@app.route("/scrub", methods=["POST"])
def scrub():
    text = request.form.get("input_text", "")
    profile = request.form.get("profile", "general")
    if not text.strip():
        return render_template("index.html", output_text="Please enter text.")
    output = scrub_text(text, profile)
    return render_template("index.html", input_text=text, output_text=output, current_profile=profile)

if __name__ == "__main__":
    app.run(debug=True)