using System;
using System.Speech.Recognition;
public static class ReflexSpeech {
    public static int Main(string[] args) {
        try {
            if (args.Length != 1) return 2;
            switch (args[0]) {
                case "mic": Run(false); break;
                case "test": Run(true); break;
                case "calculate": PrivateCalculator.Run(); break;
                default: return 2;
            }
            return 0;
        } catch (Exception e) {
            Console.Error.WriteLine(e.ToString());
            return 1;
        }
    }
    public static void Run(bool test) {
        using(var r = new SpeechRecognitionEngine(new System.Globalization.CultureInfo("en-US"))) {
            var grammar = new GrammarBuilder(new Choices(
                "click alpha","click bravo","click delta","click echo","click hotel","click tango",
                "calculate two forty five times eighteen","stop","cancel","shuffle","open calculator","open notepad","type hello world"));
            grammar.Culture = r.RecognizerInfo.Culture;
            r.LoadGrammar(new Grammar(grammar));
            r.SpeechDetected += (s,e) => Console.WriteLine("begin ");
            r.SpeechHypothesized += (s,e) => Console.WriteLine("partial " + e.Result.Text);
            r.SpeechRecognized += (s,e) => Console.WriteLine(
                e.Result.Confidence >= 0.65 ? "final " + e.Result.Text : "reject ");
            r.SpeechRecognitionRejected += (s,e) => Console.WriteLine("reject ");
            if (test) {
                using (var synth = new System.Speech.Synthesis.SpeechSynthesizer())
                using (var wav = new System.IO.MemoryStream()) {
                    synth.SelectVoiceByHints(System.Speech.Synthesis.VoiceGender.Female);
                    synth.SetOutputToWaveStream(wav);
                    synth.Speak("click alpha");
                    synth.SetOutputToNull();
                    wav.Position = 0;
                    r.SetInputToWaveStream(wav);
                    var result = r.Recognize();
                    if (result == null || result.Text != "click alpha" || result.Confidence < 0.65)
                        throw new InvalidOperationException("Recognition did not match");
                    Console.WriteLine("PASS synthesized WAV: " + result.Text + " confidence " + result.Confidence);
                }
                return;
            }
            r.SetInputToDefaultAudioDevice();
            Console.WriteLine("ready ");
            r.RecognizeAsync(RecognizeMode.Multiple);
            Console.ReadLine();
            r.RecognizeAsyncCancel();
        }
    }
}



