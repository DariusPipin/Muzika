import os
import openai
import streamlit as st
from dotenv import load_dotenv
from pydantic import BaseModel
from music import Piano


class Note(BaseModel):
    note: str
    duration: float


class OutputFormat(BaseModel):
    composition_description: str
    given_notes: list[Note]


def note_to_tuple(notes):
    return [(note.note, note.duration) for note in notes]


def main():
    load_dotenv()

    st.title("Muzika")

    if "previous_id" not in st.session_state:
        st.session_state.previous_id = None

    if "messages" not in st.session_state:
        st.session_state.messages = []

    if "client" not in st.session_state:
        st.session_state.client = openai.OpenAI(
            api_key=os.environ["OPENAI_API_KEY"]
        )

    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if prompt := st.chat_input("What is up?"):
        st.session_state.messages.append(
            {"role": "user", "content": prompt}
        )

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            response = st.session_state.client.responses.parse(
                model="gpt-5-nano",
                instructions=(
                    "You are the best piano player in the world. "
                    "Express emotions using piano music by outputting "
                    "an array of (note, duration) tuples."
                ),
                input=prompt,
                previous_response_id=st.session_state.previous_id,
                text_format=OutputFormat,
            )

            st.session_state.previous_id = response.id
            parsed = response.output_parsed

            description = parsed.composition_description
            formatted_notes = note_to_tuple(parsed.given_notes)

            st.markdown(f"{description}\n\n{formatted_notes}")

            # 🎵 Generate & play audio in browser
            audio_bytes = Piano.generate_song(formatted_notes)
            st.audio(audio_bytes, format="audio/wav")

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": f"{description}\n{formatted_notes}",
            }
        )


if __name__ == "__main__":
    main()
