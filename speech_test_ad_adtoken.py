import os
import azure.cognitiveservices.speech as speechsdk



def transcribe():
    # This example requires environment variables named "SPEECH_KEY" and "SPEECH_REGION"
    # speech_config = speechsdk.SpeechConfig(subscription=os.environ.get('SPEECH_KEY'), region=os.environ.get('SPEECH_REGION'))
    # speech_config.speech_recognition_language="en-US"

    resourceId =  "/subscriptions/45802555-4bf7-4c70-9d51-abeac87c0b20/resourceGroups/test_demo/providers/Microsoft.CognitiveServices/accounts/speech-moe-test"
    region = "southeastasia"
    speech_key = "ab2e3e56d4ca46188526d1e786d11caf"
    endpoint_1 = "wss://moe-test.cognitiveservices.azure.com/stt/speech/recognition/conversation/cognitiveservices/v1?language=en-US"

    from azure.identity import  InteractiveBrowserCredential
    ibc = InteractiveBrowserCredential()

    # # from azure.identity import  DefaultAzureCredential
    # # ibc = DefaultAzureCredential()
    aadToken = ibc.get_token("https://cognitiveservices.azure.com/.default")
    # # You need to include the "aad#" prefix and the "#" (hash) separator between resource ID and AAD access token.
    authorizationToken = "aad#" + resourceId + "#" + aadToken.token
    #speechConfig = speechsdk.SpeechConfig(auth_token=authorizationToken, region=region)
    #speechConfig = speechsdk.SpeechConfig(subscription=speech_key, region=region)
    # speechConfig = speechsdk.SpeechConfig(subscription=speech_key, endpoint=endpoint_1)
    speechConfig = speechsdk.SpeechConfig(endpoint=endpoint_1)
    speechConfig.authorization_token = authorizationToken
    speechConfig.speech_recognition_language="en-US"

    #audio_config = speechsdk.audio.AudioConfig(use_default_microphone=True)
    audio_config = speechsdk.audio.AudioConfig(filename="wikipediaOcelot.wav")
    speech_recognizer = speechsdk.SpeechRecognizer(speech_config=speechConfig, audio_config=audio_config)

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

transcribe()