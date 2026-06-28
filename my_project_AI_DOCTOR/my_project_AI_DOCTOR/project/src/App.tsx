import { useState, useRef, useEffect } from 'react';

const SYSTEM = `You are Dr. AI, a compassionate and knowledgeable medical AI assistant.
You help users understand symptoms, provide general health information, and guide them to seek appropriate care.
Always:
- Be warm, clear, and empathetic
- Ask clarifying questions when needed
- Remind users to see a real doctor for diagnosis
- For emergencies mention calling emergency services
- Keep responses concise but thorough
- Use simple language, avoid heavy jargon
- Format with short paragraphs, no markdown symbols`;

type Role = 'user' | 'assistant';
interface Message { role: Role; content: string; }

export default function App() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [history, setHistory] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [showConfirm, setShowConfirm] = useState(false);
  const [showChips, setShowChips] = useState(true);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const CHIPS = ['I have a headache', 'Fever symptoms', 'Stomach pain', 'Feeling anxious', 'Cold & cough'];

  const scroll = () => messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  useEffect(() => { scroll(); }, [messages, isTyping]);

  useEffect(() => {
    setMessages([{ role: 'assistant', content: "Hello! I'm Dr. AI 👋\n\nI'm here to help you understand your symptoms and guide you toward the right care. Please remember I'm an AI — always consult a real doctor for any diagnosis.\n\nHow are you feeling today?" }]);
  }, []);

  const sendMessage = async (text: string) => {
    if (!text.trim() || isTyping) return;
    setIsTyping(true);
    setShowChips(false);

    const userMsg: Message = { role: 'user', content: text };
    const newHistory = [...history, userMsg];
    setMessages(prev => [...prev, userMsg]);
    setHistory(newHistory);

    try {
      const res = await fetch('https://api.anthropic.com/v1/messages', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          model: 'claude-sonnet-4-20250514',
          max_tokens: 1000,
          system: SYSTEM,
          messages: newHistory,
        }),
      });
      const data = await res.json();
      const reply = data.content?.[0]?.text || 'Sorry, I could not process that.';
      const assistantMsg: Message = { role: 'assistant', content: reply };
      setMessages(prev => [...prev, assistantMsg]);
      setHistory(prev => [...prev, assistantMsg]);
    } catch {
      setMessages(prev => [...prev, { role: 'assistant', content: 'Connection error. Please try again.' }]);
    }
    setIsTyping(false);
  };

  const handleSend = () => {
    sendMessage(input.trim());
    setInput('');
  };

  const doReset = () => {
    setShowConfirm(false);
    setHistory([]);
    setShowChips(true);
    setMessages([{ role: 'assistant', content: "Hello! I'm Dr. AI 👋\n\nI'm here to help you understand your symptoms and guide you toward the right care. Please remember I'm an AI — always consult a real doctor for any diagnosis.\n\nHow are you feeling today?" }]);
  };

  return (
    <div className="min-h-screen bg-[#f7f9f8] flex justify-center">
      <div className="relative w-full max-w-2xl flex flex-col h-screen bg-white border-x border-black/5">

        {/* Header */}
        <header className="flex items-center justify-between px-5 py-4 border-b border-black/5 flex-shrink-0">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-full bg-[#E1F5EE] border border-[#9FE1CB] flex items-center justify-center text-lg">🩺</div>
            <div>
              <h1 className="text-sm font-semibold text-gray-900">Dr. AI</h1>
              <p className="text-xs text-[#1D9E75] font-medium flex items-center gap-1">
                <span className="w-1.5 h-1.5 rounded-full bg-[#1D9E75] inline-block"></span>
                Online — General Health Assistant
              </p>
            </div>
          </div>
          <button
            onClick={() => setShowConfirm(true)}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-full border border-black/10 text-xs font-medium text-gray-500 hover:bg-red-50 hover:text-red-600 hover:border-red-200 transition-all"
          >
            <svg className="w-3.5 h-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/>
              <path d="M3 3v5h5"/>
            </svg>
            Reset chat
          </button>
        </header>

        {/* Disclaimer */}
        <div className="mx-4 mt-3 px-3 py-2 bg-amber-50 border border-amber-200 rounded-xl text-xs text-amber-800 leading-relaxed flex-shrink-0">
          ⚠️ For informational purposes only. Not a substitute for professional medical advice. For emergencies call <strong>115</strong> or visit your nearest hospital.
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto px-4 py-4 flex flex-col gap-3">
          {messages.map((msg, i) => (
            <div key={i} className={`flex gap-2.5 ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}>
              <div className={`w-8 h-8 rounded-full flex-shrink-0 flex items-center justify-center text-sm border ${msg.role === 'assistant' ? 'bg-[#E1F5EE] border-[#9FE1CB]' : 'bg-gray-50 border-gray-200'}`}>
                {msg.role === 'assistant' ? '🩺' : '🧑'}
              </div>
              <div className={`max-w-[75%] px-3.5 py-2.5 rounded-2xl text-sm leading-relaxed whitespace-pre-wrap ${
                msg.role === 'assistant'
                  ? 'bg-gray-50 border border-black/5 rounded-tl-sm text-gray-800'
                  : 'bg-[#1D9E75] text-white rounded-tr-sm'
              }`}>
                {msg.content}
              </div>
            </div>
          ))}

          {isTyping && (
            <div className="flex gap-2.5">
              <div className="w-8 h-8 rounded-full bg-[#E1F5EE] border border-[#9FE1CB] flex items-center justify-center text-sm">🩺</div>
              <div className="bg-gray-50 border border-black/5 rounded-2xl rounded-tl-sm px-4 py-3 flex items-center gap-1">
                {[0, 1, 2].map(i => (
                  <span key={i} className="w-1.5 h-1.5 bg-gray-400 rounded-full inline-block animate-bounce" style={{ animationDelay: `${i * 0.2}s` }}></span>
                ))}
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Quick chips */}
        {showChips && (
          <div className="px-4 pb-2 flex flex-wrap gap-2 flex-shrink-0">
            {CHIPS.map(chip => (
              <button key={chip} onClick={() => sendMessage(chip)}
                className="px-3 py-1.5 bg-[#E1F5EE] border border-[#9FE1CB] text-[#0F6E56] text-xs font-medium rounded-full hover:bg-[#9FE1CB] transition-all">
                {chip}
              </button>
            ))}
          </div>
        )}

        {/* Input */}
        <div className="px-4 py-3 border-t border-black/5 flex items-end gap-2.5 flex-shrink-0 bg-white">
          <textarea
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); handleSend(); } }}
            placeholder="Describe your symptoms…"
            rows={1}
            className="flex-1 resize-none rounded-xl border border-black/10 bg-[#f7f9f8] px-3.5 py-2.5 text-sm text-gray-800 outline-none focus:border-[#1D9E75] placeholder-gray-400 max-h-24 leading-relaxed"
          />
          <button
            onClick={handleSend}
            disabled={!input.trim() || isTyping}
            className="w-10 h-10 rounded-full bg-[#1D9E75] hover:bg-[#0F6E56] disabled:bg-gray-200 flex items-center justify-center transition-all flex-shrink-0"
          >
            <svg className="w-4 h-4 fill-white" viewBox="0 0 24 24">
              <path d="M22 2L11 13M22 2L15 22 11 13 2 9l20-7z"/>
            </svg>
          </button>
        </div>

        {/* Reset Confirm Modal */}
        {showConfirm && (
          <div className="absolute inset-0 bg-black/30 flex items-center justify-center z-10">
            <div className="bg-white rounded-2xl p-6 w-72 border border-black/5 text-center">
              <h3 className="font-semibold text-gray-900 mb-2">Reset conversation?</h3>
              <p className="text-sm text-gray-500 mb-5 leading-relaxed">This will clear all messages and start fresh. This cannot be undone.</p>
              <div className="flex gap-2.5">
                <button onClick={() => setShowConfirm(false)}
                  className="flex-1 py-2 rounded-xl border border-black/10 text-sm font-medium text-gray-600 bg-gray-50 hover:bg-gray-100 transition-all">
                  Cancel
                </button>
                <button onClick={doReset}
                  className="flex-1 py-2 rounded-xl bg-red-500 hover:bg-red-600 text-white text-sm font-medium transition-all">
                  Yes, reset
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}