import os
import azure.cognitiveservices.speech as speechsdk
from dotenv import load_dotenv



def transcribe():
    # This example requires environment variables named "SPEECH_KEY" and "SPEECH_REGION"
    # print(os.environ.get('SPEECH_KEY'))
    # print(os.environ.get('SPEECH_REGION'))
    SPEECH_KEY = 'dc24f893fece4b3eb3e2ce390bf8b74a'
    SPEECH_REGION = 'eastasia'
    speech_config = speechsdk.SpeechConfig(subscription=SPEECH_KEY, region=SPEECH_REGION)
    speech_config.set_property(speechsdk.PropertyId.Speech_LogFilename, "C:\\logs\\test.log")
    speech_config.speech_recognition_language="en-US"
    #speech_config.set_property_by_name("OPENSSL_DISABLE_CRL_CHECK", "true")
    # speech_config.set_property(speechsdk.PropertyId.SpeechServiceConnection_InitialSilenceTimeoutMs, "9000")
    # speech_config.set_property(speechsdk.PropertyId.Speech_SegmentationSilenceTimeoutMs, "2000")
    # speech_config.set_property(speechsdk.PropertyId.SpeechServiceConnection_EndSilenceTimeoutMs, "6000")
    speech_config.enable_audio_logging()
    speech_config.set_property_by_name("OPENSSL_CONTINUE_ON_CRL_DOWNLOAD_FAILURE", "true")

    #audio_config = speechsdk.audio.AudioConfig(use_default_microphone=True)
    audio_config = speechsdk.audio.AudioConfig(filename="wikipediaOcelot.wav")
    speech_recognizer = speechsdk.SpeechRecognizer(speech_config=speech_config, audio_config=audio_config)

    #print("Speak into your microphone.")
    speech_recognition_result = speech_recognizer.recognize_once_async().get()

    if speech_recognition_result.reason == speechsdk.ResultReason.RecognizedSpeech:
        print("Recognized: {}".format(speech_recognition_result.text))
    elif speech_recognition_result.reason == speechsdk.ResultReason.NoMatch:
        print("No speech could be recognized: {}".format(speech_recognition_result.no_match_details))
    elif speech_recognition_result.reason == speechsdk.ResultReason.Canceled:
        cancellation_details = speech_recognition_result.cancellation_details
        print("Speech Recognition canceled: {}".format(cancellation_details.reason))
        if cancellation_details.reason == speechsdk.CancellationReason.Error:
            print("Error details: {}".format(cancellation_details.error_details))
            print("Did you set the speech resource key and region values?")

#load_dotenv()
transcribe()