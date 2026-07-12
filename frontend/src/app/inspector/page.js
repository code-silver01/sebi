"use client";
import { useState, useRef, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import Sidebar from "@/components/Sidebar";
import { askInspector, getQuiz, gradeQuiz } from "@/lib/api";

export default function InspectorPage() {
  const [mode, setMode] = useState("ask"); // "ask" or "quiz"
  const [messages, setMessages] = useState([
    { role: "assistant", content: "Hi! I'm the Inspector. Ask me any compliance question, or switch to 'Quiz Me' to test your knowledge.", citation: null }
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [activeQuiz, setActiveQuiz] = useState(null);
  
  const endOfMessagesRef = useRef(null);
  const brokerId = typeof window !== "undefined" ? localStorage.getItem("saathi_broker_id") : null;

  // Scroll to bottom
  useEffect(() => {
    endOfMessagesRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const handleAsk = async (e) => {
    e.preventDefault();
    if (!input.trim() || loading || !brokerId) return;

    const userQ = input;
    setInput("");
    setMessages(prev => [...prev, { role: "user", content: userQ }]);
    setLoading(true);

    try {
      const res = await askInspector(parseInt(brokerId), userQ);
      setMessages(prev => [...prev, { role: "assistant", content: res.answer }]);
    } catch (err) {
      setMessages(prev => [...prev, { role: "assistant", content: "Sorry, I'm having trouble connecting to the rulebook right now." }]);
    } finally {
      setLoading(false);
    }
  };

  const handleStartQuiz = async () => {
    setLoading(true);
    setMode("quiz");
    setMessages([{ role: "assistant", content: "Let's test your knowledge. Let me find a scenario..." }]);
    
    try {
      const quiz = await getQuiz(parseInt(brokerId));
      setActiveQuiz(quiz);
      setMessages(prev => [...prev, { 
        role: "assistant", 
        content: `**Scenario:**\n${quiz.question}`,
        isQuiz: true
      }]);
    } catch (err) {
      setMessages([{ role: "assistant", content: "Failed to generate a quiz right now." }]);
      setMode("ask");
    } finally {
      setLoading(false);
    }
  };

  const handleAnswerQuiz = async (e) => {
    e.preventDefault();
    if (!input.trim() || loading || !activeQuiz) return;

    const userAns = input;
    setInput("");
    setMessages(prev => [...prev, { role: "user", content: userAns }]);
    setLoading(true);

    try {
      const result = await gradeQuiz({
        obligation_id: activeQuiz.obligation_id,
        question: activeQuiz.question,
        expected_answer: activeQuiz.expected_answer,
        user_answer: userAns,
        clause_ref: activeQuiz.clause_ref,
      });

      const passMsg = result.verdict === "pass" 
        ? "✅ **Correct!** " 
        : "❌ **Not quite.** ";

      setMessages(prev => [...prev, { 
        role: "assistant", 
        content: passMsg + result.explanation
      }]);
      setActiveQuiz(null); // End current quiz, user can click "Next Question"
    } catch (err) {
      setMessages(prev => [...prev, { role: "assistant", content: "Failed to grade your answer." }]);
    } finally {
      setLoading(false);
    }
  };

  const toggleMode = (newMode) => {
    if (loading) return;
    setMode(newMode);
    setActiveQuiz(null);
    if (newMode === "ask") {
      setMessages([{ role: "assistant", content: "We're back in Q&A mode. What do you need to know about your obligations?" }]);
    } else {
      handleStartQuiz();
    }
  };

  return (
    <div className="flex min-h-screen bg-background">
      <Sidebar />
      <main className="flex-1 flex flex-col items-center">
        <div className="w-full max-w-3xl flex-1 flex flex-col h-screen">
          
          {/* Header */}
          <div className="p-6 border-b border-border flex items-center justify-between shrink-0 bg-background/95 backdrop-blur z-10">
            <div>
              <h1 className="text-xl font-bold flex items-center gap-2">
                <span>💬</span> Ask the Inspector
              </h1>
              <p className="text-xs text-muted mt-1">Grounded purely in your SEBI obligations.</p>
            </div>
            
            {/* Mode Toggle */}
            <div className="bg-card border border-border rounded-lg p-1 flex">
              <button
                onClick={() => toggleMode("ask")}
                className={`px-4 py-1.5 text-sm rounded-md transition-colors cursor-pointer ${
                  mode === "ask" ? "bg-accent-light text-white shadow" : "text-muted hover:text-foreground"
                }`}
              >
                Ask Questions
              </button>
              <button
                onClick={() => toggleMode("quiz")}
                className={`px-4 py-1.5 text-sm rounded-md transition-colors cursor-pointer flex items-center gap-2 ${
                  mode === "quiz" ? "bg-amber-500 text-white shadow" : "text-muted hover:text-foreground"
                }`}
              >
                Quiz Me 🎯
              </button>
            </div>
          </div>

          {/* Chat History */}
          <div className="flex-1 overflow-y-auto p-6 space-y-6">
            <AnimatePresence initial={false}>
              {messages.map((msg, i) => (
                <motion.div
                  key={i}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
                >
                  <div className={`max-w-[80%] rounded-2xl px-5 py-3 ${
                    msg.role === "user" 
                      ? "bg-accent text-white rounded-tr-sm" 
                      : "bg-card border border-border rounded-tl-sm"
                  }`}>
                    <div className="text-sm whitespace-pre-wrap leading-relaxed">
                      {/* Simple markdown bold parsing */}
                      {msg.content.split(/(\*\*.*?\*\*)/).map((part, idx) => {
                        if (part.startsWith("**") && part.endsWith("**")) {
                          return <strong key={idx}>{part.slice(2, -2)}</strong>;
                        }
                        return part;
                      })}
                    </div>
                  </div>
                </motion.div>
              ))}
              
              {loading && (
                <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex justify-start">
                  <div className="bg-card border border-border rounded-2xl rounded-tl-sm px-5 py-3 flex gap-1 items-center">
                    <div className="w-1.5 h-1.5 bg-muted rounded-full animate-bounce" style={{ animationDelay: "0ms" }} />
                    <div className="w-1.5 h-1.5 bg-muted rounded-full animate-bounce" style={{ animationDelay: "150ms" }} />
                    <div className="w-1.5 h-1.5 bg-muted rounded-full animate-bounce" style={{ animationDelay: "300ms" }} />
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
            <div ref={endOfMessagesRef} />
          </div>

          {/* Input Area */}
          <div className="p-6 pt-2 shrink-0">
            {mode === "quiz" && !activeQuiz && !loading && (
              <div className="flex justify-center mb-4">
                <button
                  onClick={handleStartQuiz}
                  className="bg-amber-500 hover:bg-amber-600 text-white px-6 py-2 rounded-full font-medium transition-colors cursor-pointer"
                >
                  Next Question
                </button>
              </div>
            )}
            
            <form 
              onSubmit={mode === "quiz" ? handleAnswerQuiz : handleAsk}
              className="relative flex items-center"
            >
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                disabled={loading || (mode === "quiz" && !activeQuiz)}
                placeholder={
                  mode === "quiz" 
                    ? (activeQuiz ? "Type your answer..." : "Click Next Question...")
                    : "Ask about your compliance obligations..."
                }
                className="w-full bg-card border border-border rounded-full pl-5 pr-14 py-3.5 text-sm
                  focus:outline-none focus:border-accent-light disabled:opacity-50"
              />
              <button
                type="submit"
                disabled={!input.trim() || loading || (mode === "quiz" && !activeQuiz)}
                className="absolute right-2 top-1.5 bottom-1.5 w-10 bg-accent text-white rounded-full flex items-center justify-center
                  hover:bg-accent-light disabled:bg-muted disabled:cursor-not-allowed cursor-pointer transition-colors"
              >
                ↑
              </button>
            </form>
            <p className="text-[10px] text-muted text-center mt-3">
              Inspector only provides answers based on your actual SEBI obligations.
            </p>
          </div>

        </div>
      </main>
    </div>
  );
}
