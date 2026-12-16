import re
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer


def _ensure_nltk_data() -> None:
	# Download only missing corpora so repeated runs stay fast offline or online.
	needed = {
		"corpora/stopwords": "stopwords",
		"corpora/wordnet": "wordnet",
		"corpora/omw-1.4": "omw-1.4",
	}
	for resource_path, pkg_name in needed.items():
		try:
			nltk.data.find(resource_path)
		except LookupError:
			nltk.download(pkg_name, quiet=True)


_ensure_nltk_data()

_STOPWORDS = set(stopwords.words("english")) - {
	# Keep words that often carry meaning in operational/support questions.
	"no",
	"not",
	"can",
	"how",
	"what",
	"when",
	"where",
	"which",
	"off",
	"out",
	"up",
	"down",
}
_LEMMATIZER = WordNetLemmatizer()

FAQ_ITEMS: list[dict[str, str]] = [
	{
		"topic": "Temperature Range",
		"question": "What temperature range do standard chilled gel packs maintain?",
		"answer": (
			"Standard chilled gel packs are designed to hold 2°C to 8°C for roughly "
			"24 to 48 hours depending on ambient heat, insulation thickness, and box fill."
		),
	},
	{
		"topic": "Preconditioning",
		"question": "How long should phase-change packs be conditioned before packing?",
		"answer": (
			"Condition phase-change packs at their target set point for at least 24 hours "
			"with airflow around each pack so the core fully freezes or melts evenly."
		),
	},
	{
		"topic": "Void Fill",
		"question": "Why does empty space inside an insulated shipper hurt thermal hold time?",
		"answer": (
			"Air pockets let warm or cold air circulate and shift payloads during transit. "
			"Fill empty gaps with snug insulation or dunnage without crushing the product."
		),
	},
	{
		"topic": "Data Loggers",
		"question": "When should I activate a temperature data logger inside a shipment?",
		"answer": (
			"Start the logger right after final packing and seal the box immediately so "
			"you do not record warehouse staging spikes as transit excursions."
		),
	},
	{
		"topic": "Excursion Handling",
		"question": "What should happen if a shipment goes out of temperature range?",
		"answer": (
			"Quarantine the affected batch upon arrival, export the logger trace with "
			"timestamps and duration, and check product stability rules before releasing stock."
		),
	},
	{
		"topic": "Pack Reuse",
		"question": "Can gel packs and insulated liners be reused after a delivery?",
		"answer": (
			"Yes, if outer pouches are intact with no leaks, mold, or torn foil/foam. "
			"Sanitize surfaces, inspect seams, and re-condition before the next dispatch."
		),
	},
	{
		"topic": "Summer vs Winter",
		"question": "Do I need a different packout for hot summer routes versus cold winter routes?",
		"answer": (
			"Yes. High heat can push chilled loads above limit, while freezing winter weather "
			"can freeze sensitive liquids—always match packouts to seasonal lane profiles."
		),
	},
	{
		"topic": "Shelf Life Alerts",
		"question": "How do shelf-life estimates change when transit runs slower than planned?",
		"answer": (
			"Extra transit hours shorten remaining buffer, especially if temperatures drift "
			"near upper or lower bounds. Recalculate remaining shelf life from actual log data."
		),
	},
]


def clean_text(raw_text: str) -> str:
	"""Normalize punctuation, case, stopwords, and lemmas for similarity matching."""
	lowered = raw_text.lower()
	# Replace hyphens/slashes with spaces so terms like "pre-cool" or "24/7" stay separable.
	spaced = re.sub(r"[-_/]+", " ", lowered)
	tokens = re.findall(r"[a-z0-9°]+", spaced)

	normalized: list[str] = []
	for tok in tokens:
		if tok in _STOPWORDS or len(tok) <= 1:
			continue
		lemma = _LEMMATIZER.lemmatize(tok)
		normalized.append(lemma)

	return " ".join(normalized)
