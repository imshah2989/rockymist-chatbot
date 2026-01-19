import React, { useState, useRef, useEffect } from 'react';
import './index.css';

function App() {
  const [messages, setMessages] = useState([
    { role: 'bot', text: 'Welcome to RockyMist Guest House. I am your personal concierge. How may I assist you this evening?' }
  ]);
  const [input, setInput] = useState('');
  const [language, setLanguage] = useState('en');
  const [isLoading, setIsLoading] = useState(false);
  const [isListening, setIsListening] = useState(false);

  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleVoiceInput = () => {
    if (!('webkitSpeechRecognition' in window)) {
      alert("Voice input requires Chrome.");
      return;
    }
    const recognition = new window.webkitSpeechRecognition();
    recognition.lang = language === 'ur' ? 'ur-PK' : 'en-US';
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;
    recognition.onstart = () => setIsListening(true);
    recognition.onend = () => setIsListening(false);
    recognition.onresult = (event) => {
      setInput(event.results[0][0].transcript);
    };
    recognition.start();
  };

  // Ensure voices are loaded
  useEffect(() => {
    const loadVoices = () => {
      window.speechSynthesis.getVoices();
    };
    loadVoices();
    window.speechSynthesis.onvoiceschanged = loadVoices;
  }, []);

  const speak = (text) => {
    // Cancel any ongoing speech
    window.speechSynthesis.cancel();

    setTimeout(() => {
      const utterance = new SpeechSynthesisUtterance(text);
      const voices = window.speechSynthesis.getVoices();
      let selectedVoice = null;

      if (language === 'ur') {
        const urduVoice = voices.find(v => v.lang.includes('ur'));
        const hindiVoice = voices.find(v => v.lang.includes('hi'));
        const arabicVoice = voices.find(v => v.lang.includes('ar'));

        selectedVoice = urduVoice || hindiVoice || arabicVoice;

        // CRITICAL: If no Urdu/Hindi/Arabic voice, do NOT use default English voice.
        // It's better to stay silent or try to prompt OS handling.
        if (!selectedVoice) {
          console.warn("No suitable Urdu/Hindi/Arabic voice found.");
          // We set lang to 'ur-PK' and hope the browser can handle it remotely or natively without an explicit voice object
          utterance.lang = 'ur-PK';
        }
      }

      if (selectedVoice) {
        utterance.voice = selectedVoice;
        utterance.lang = selectedVoice.lang;
      }

      utterance.rate = 0.9;
      // Do not speak if we are in Urdu mode but the resolved voice is English (common browser bug)
      if (language === 'ur' && utterance.voice && utterance.voice.lang.startsWith('en')) {
        console.error("Aborting speech: Browser tried to use English voice for Urdu.");
        return;
      }

      console.log("Speaking:", text, "Voice:", selectedVoice?.name, "Lang:", utterance.lang);
      window.speechSynthesis.speak(utterance);
    }, 50);
  };

  const handleSend = async (textToSend = input) => {
    if (!textToSend.trim()) return;

    const userMsg = { role: 'user', text: textToSend };
    setMessages(prev => [...prev, userMsg]);
    setInput('');
    setIsLoading(true);

    try {
      const response = await fetch(`${import.meta.env.VITE_API_BASE_URL}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: textToSend, language })
      });
      const data = await response.json();
      const botMsg = { role: 'bot', text: data.response };
      setMessages(prev => [...prev, botMsg]);
      speak(data.response);
    } catch (error) {
      setMessages(prev => [...prev, { role: 'bot', text: "I apologize, but I am unable to connect to the server." }]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-rocky-black bg-mountain-night bg-cover bg-center flex items-center justify-center p-4">
      {/* Dark Overlay */}
      <div className="absolute inset-0 bg-black/60 backdrop-blur-[2px]"></div>

      {/* Main Glass Card */}
      <div className="relative w-full max-w-5xl h-[90vh] bg-glass-dark backdrop-blur-xl border border-glass-border rounded-[32px] overflow-hidden flex flex-col shadow-2xl animate-fade-in transition-all duration-500">

        {/* Header - Luxury Bar */}
        <div className="px-8 py-6 border-b border-glass-border flex justify-between items-center bg-black/20">
          <div className="flex items-center space-x-4">
            <div className="h-12 w-12 rounded-full border border-rocky-gold/30 bg-gradient-to-br from-rocky-gold to-yellow-700 flex items-center justify-center shadow-[0_0_15px_rgba(212,175,55,0.3)]">
              <span className="font-serif text-white font-bold text-xl">R</span>
            </div>
            <div>
              <h1 className="font-serif text-2xl text-white tracking-wide">RockyMist</h1>
              <p className="font-sans text-xs text-rocky-gold uppercase tracking-[0.2em]">Luxury Concierge</p>
            </div>
          </div>

          {/* Language Toggle - Elegant Pills */}
          <div className="flex bg-black/40 rounded-full p-1 border border-white/5">
            <button
              onClick={() => setLanguage('en')}
              className={`px-6 py-2 rounded-full text-xs font-medium tracking-wider transition-all duration-300 ${language === 'en' ? 'bg-rocky-gold text-black shadow-lg' : 'text-gray-400 hover:text-white'}`}
            >
              ENGLISH
            </button>
            <button
              onClick={() => setLanguage('ur')}
              className={`px-6 py-2 rounded-full text-xs font-medium tracking-wider transition-all duration-300 ${language === 'ur' ? 'bg-rocky-gold text-black shadow-lg' : 'text-gray-400 hover:text-white'}`}
            >
              اردو
            </button>
          </div>
        </div>

        {/* Chat Area */}
        <div className="flex-1 overflow-y-auto p-8 space-y-8 scroll-smooth">
          {messages.map((msg, idx) => (
            <div key={idx} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'} group`}>

              {msg.role === 'bot' && (
                <div className="w-8 h-8 rounded-full bg-white/5 border border-white/10 flex items-center justify-center mr-4 mt-1 flex-shrink-0">
                  <span className="text-rocky-gold text-[10px]">AI</span>
                </div>
              )}

              <div className={`max-w-[70%] p-6 rounded-2xl text-sm md:text-[15px] leading-relaxed relative transition-all duration-300 ${msg.role === 'user'
                ? 'bg-rocky-gold text-black font-medium shadow-[0_4px_20px_rgba(212,175,55,0.2)] rounded-tr-none'
                : 'bg-glass-light border border-white/5 text-gray-200 shadow-lg rounded-tl-none hover:bg-white/10'
                } ${language === 'ur' ? 'font-urdu text-base leading-relaxed' : 'font-sans'}`}>
                {msg.text}
              </div>

            </div>
          ))}

          {isLoading && (
            <div className="flex items-center space-x-2 pl-12 opacity-50">
              <div className="w-2 h-2 bg-rocky-gold rounded-full animate-bounce"></div>
              <div className="w-2 h-2 bg-rocky-gold rounded-full animate-bounce delay-100"></div>
              <div className="w-2 h-2 bg-rocky-gold rounded-full animate-bounce delay-200"></div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Input Area - Floating Bar */}
        <div className="p-8 pt-0 bg-gradient-to-t from-black/80 to-transparent">
          <div className="bg-glass-light backdrop-blur-md border border-white/10 rounded-full p-2 flex items-center shadow-2xl transition-all duration-300 hover:border-rocky-gold/30 ring-1 ring-white/5 focus-within:ring-rocky-gold/50">

            {/* Voice Mic */}
            <button
              onClick={handleVoiceInput}
              className={`h-12 w-12 rounded-full flex items-center justify-center transition-all duration-300 ${isListening
                ? 'bg-red-500/80 text-white animate-pulse-glow'
                : 'text-gray-400 hover:text-rocky-gold hover:bg-white/5'
                }`}
            >
              <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z" />
              </svg>
            </button>

            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleSend()}
              placeholder={language === 'ur' ? "آج میں آپ کی کیا خدمت کر سکتا ہوں؟" : "Ask about availability, amenities, or location..."}
              className={`flex-1 bg-transparent border-none outline-none text-white px-4 py-3 placeholder-gray-500 ${language === 'ur' ? 'font-urdu leading-loose text-lg' : 'font-sans'}`}
            />

            {/* Send Button */}
            <button
              onClick={() => handleSend()}
              className="h-12 w-12 rounded-full bg-rocky-gold text-black flex items-center justify-center hover:bg-yellow-400 transition-all duration-300 shadow-lg transform active:scale-95"
            >
              <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                <path d="M10.894 2.553a1 1 0 00-1.788 0l-7 14a1 1 0 001.169 1.409l5-1.429A1 1 0 009 15.571V11a1 1 0 112 0v4.571a1 1 0 00.725.962l5 1.428a1 1 0 001.17-1.408l-7-14z" />
              </svg>
            </button>
          </div>

          <div className="text-center mt-4">
            <p className="text-[10px] text-gray-600 tracking-[0.3em] font-sans">POWERED BY ROCKYMIST AI</p>
          </div>
        </div>

      </div>
    </div>
  );
}

export default App;
