import streamlit as st
from matcher import FaqMatcher

st.set_page_config(page_title="Cold-Chain FAQ Bot", page_icon="❄️", layout="centered")


@st.cache_resource
def load_matcher() -> FaqMatcher:
	return FaqMatcher(min_score=0.20)


matcher = load_matcher()

st.title("Cold-Chain & Packaging FAQ Bot")
st.caption("Ask about gel packs, conditioning, void fill, loggers, excursions, or reuse.")

if "messages" not in st.session_state:
	st.session_state.messages = [
		{
			"role": "assistant",
			"content": "Hi—ask a question about thermal packaging or cold-chain handling.",
			"meta": None,
		}
	]

quick_prompts = [
	"How long do chilled gel packs last?",
	"When do I turn on the data logger?",
	"Can we reuse gel packs?",
	"What if a box goes out of temp?",
]

cols = st.columns(2)
for idx, sample in enumerate(quick_prompts):
	if cols[idx % 2].button(sample, use_container_width=True):
		st.session_state.pending_input = sample

for msg in st.session_state.messages:
	with st.chat_message(msg["role"]):
		st.write(msg["content"])
		if msg.get("meta"):
			st.caption(msg["meta"])

typed_prompt = st.chat_input("Type your question...")
prompt = st.session_state.pop("pending_input", None) or typed_prompt

if prompt:
	st.session_state.messages.append({"role": "user", "content": prompt, "meta": None})
	with st.chat_message("user"):
		st.write(prompt)

	result = matcher.ask(prompt)
	meta_line = (
		f"Topic: {result.topic} · similarity: {result.score:.2f}"
		if result.is_fallback
		else f'Matched: "{result.matched_question}" ({result.score:.2f})'
	)

	with st.chat_message("assistant"):
		st.write(result.answer)
		st.caption(meta_line)

	st.session_state.messages.append(
		{"role": "assistant", "content": result.answer, "meta": meta_line}
	)
