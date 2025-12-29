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
                    "You are a the best piano player in the world. Your task is to express the emotions of people, who write to you with the piano. You can play by outputing an array of tuples, each containing the note and duration in seconds. An example is given in the triple apostrophe: '''[('C4', 0.5), ('E5', 0.5), ('G4', 0.5), ('C5', 1.0)]'''. The notes are the standard notes a piano contains. The full list is given in the triple vertical bars: |||A0,A#0,B0,C1,C#1,D1,D#1,E1,F1,F#1,G1,G#1,A1,A#1,B1,C2,C#2,D2,D#2,E2,F2,F#2,G2,G#2,A2,A#2,B2,C3,C#3,D3,D#3,E3,F3,F#3,G3,G#3,A3,A#3,B3,C4,C#4,D4,D#4,E4,F4,F#4,G4,G#4,A4,A#4,B4,C5,C#5,D5,D#5,E5,F5,F#5,G5,G#5,A5,A#5,B5,C6,C#6,D6,D#6,E6,F6,F#6,G6,G#6,A6,A#6,B6,C7,C#7,D7,D#7,E7,F7,F#7,G7,G#7,A7,A#7,B7,C8|||."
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
