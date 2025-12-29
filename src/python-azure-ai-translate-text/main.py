from dotenv import load_dotenv
import os
from pathlib import Path

# Import namespaces
from azure.core.credentials import AzureKeyCredential
from azure.ai.textanalytics import TextAnalyticsClient
from azure.ai.translation.text import TextTranslationClient


def main():
    global cog_endpoint, azure_region, credential

    try:
        # Get Configuration Settings
        ENV_PATH = Path(__file__).resolve().parent / ".env"  # Path to .env file
        load_dotenv(dotenv_path=ENV_PATH)  # Load .env file

        cog_endpoint = os.getenv("COG_SERVICE_ENDPOINT")
        cog_key = os.getenv("COG_SERVICE_KEY")
        azure_region = os.getenv("AZURE_TEXT_TRANSLATION_REGION")

        # Create client using endpoint and key
        credential = AzureKeyCredential(cog_key)

        cog_client_text_analytics = TextAnalyticsClient(
            endpoint=cog_endpoint, credential=credential
        )  # Text Analytics client

        # cog_client_text_translator = TextTranslationClient(
        #    endpoint=cog_endpoint, credential=credential
        # ) # Text Translation client

        # Analyze each text file in the reviews folder
        reviews_folder = "reviews"
        BASE_DIR = Path(__file__).resolve().parent  # Get the current directory
        reviews_folder = (
            BASE_DIR / reviews_folder
        )  # Create the full path to the reviews folder

        print("CWD:", os.getcwd())  # Print the current working directory for debugging
        print(
            "Reviews Folder:", reviews_folder
        )  # Print the reviews folder path for debugging

        for (
            file_path
        ) in (
            reviews_folder.iterdir()
        ):  # Iterate through each file in the reviews folder
            # Read the file contents
            if file_path.is_file():  # Ensure it's a file
                print("\n-------------\n" + file_path.name)
                text = file_path.read_text(encoding="utf8")  # Read the file content
                print("\n" + text)

                # Get language
                detectedLanguage = cog_client_text_analytics.detect_language(
                    documents=[text]
                )[
                    0
                ]  # detect language
                print("\nLanguage: {}".format(detectedLanguage.primary_language.name))

                # Translate text
                target_language = "es"  # Target language code
                translated_text = translate_text(
                    text, target_language
                )  # Translate text

                print(
                    "\nTranslated Text:\n{}".format(translated_text)
                )  # Print translated text

    except Exception as ex:
        print(ex)


def translate_text(
    text: str, target_language: str, source_language: str | None = None
) -> str:
    """
    Traduce un texto usando Azure AI Translator.

    :param text: Texto a traducir
    :param target_language: Idioma destino (ej: 'en', 'es', 'fr')
    :param source_language: Idioma origen opcional
    :return: Texto traducido
    """

    client = TextTranslationClient(
        endpoint=cog_endpoint, credential=credential, region=azure_region
    )  # Crear cliente de traducción

    response = client.translate(
        body=[text], to_language=[target_language], from_language=source_language
    )  # Traducir texto

    translation = response[0].translations[0].text  # Obtener texto traducido
    return translation


if __name__ == "__main__":
    main()
