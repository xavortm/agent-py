import argparse
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from call_function import available_functions, call_function
from prompts import system_prompt

load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError("API key not set")

client = genai.Client(api_key=api_key)

parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()
messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]


def agent() -> bool:

    # The final part where we test if it works:
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
        ),
    )

    # This bit caries over the history of our agent run.
    if response.candidates:
        for candidate in response.candidates:
            messages.append(candidate.content)

    if not response.usage_metadata:
        raise RuntimeError("No usage metadata found")

    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

    function_responses = []

    if response.function_calls:
        for function_call in response.function_calls:
            function_call_result = call_function(function_call)

            if (
                not function_call_result.parts
                or not function_call_result.parts[0].function_response
                or not function_call_result.parts[0].function_response.response
            ):
                raise Exception("Function call did not return any result")

            function_responses.append(function_call_result.parts[0])

            if args.verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")

            # Not sure if this is correct. Goal - save each function call result.
            messages.append(
                types.Content(
                    role="user",
                    parts=function_responses,
                )
            )
    else:
        print(response.text)
        return True

    return False


def main():
    call_limit: int = 20

    for iterations in range(call_limit):
        no_more_calls = agent()

        if no_more_calls:
            break

        if iterations == call_limit - 1:
            print(
                f"The agent couldn't complete it's task in the allocated call limit ({call_limit})."
            )
            exit(0)


if __name__ == "__main__":
    main()
