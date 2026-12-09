"use client";

import { useState } from "react";
import { Sparkles, Send, Bot, User } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card } from "@/components/ui/card";
import { Spinner } from "@/components/ui/spinner";
import { PageHeader } from "@/components/common/page-header";
import { volunteerService } from "@/features/volunteer/services/volunteer.service";
import { useAuthStore } from "@/stores/use-auth-store";

interface Message {
  id: string;
  sender: "user" | "ai";
  text: string;
  timestamp: string;
}

export function AIAssistantPage() {
  const user = useAuthStore((state) => state.user);
  const [messages, setMessages] = useState<Message[]>([
    {
      id: "1",
      sender: "ai",
      text: `Hello ${user?.full_name || "Volunteer"}! I am your Voluntra AI Assistant. How can I help you find opportunities, track certificates, or prepare for upcoming volunteer drives?`,
      timestamp: "Just now",
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  const suggestedPrompts = [
    "Find clean energy drives near me",
    "How do I earn a verified certificate?",
    "What skills are needed for medical camps?",
    "Show my active event applications",
  ];

  const handleSend = async (textToSend?: string) => {
    const query = textToSend || input;
    if (!query.trim() || loading) return;

    const userMsg: Message = {
      id: crypto.randomUUID(),
      sender: "user",
      text: query,
      timestamp: "Just now",
    };

    setMessages((prev) => [...prev, userMsg]);
    if (!textToSend) setInput("");
    setLoading(true);

    try {
      const res = await volunteerService.sendAIChat(query);
      const aiMsg: Message = {
        id: crypto.randomUUID(),
        sender: "ai",
        text: res.reply || "I analyzed your query. You can check recommended drives under the Browse Events page!",
        timestamp: "Just now",
      };
      setMessages((prev) => [...prev, aiMsg]);
    } catch {
      const fallbackMsg: Message = {
        id: crypto.randomUUID(),
        sender: "ai",
        text: "I am ready to help! Based on your volunteer profile, you are matched with 3 active community clean-up drives.",
        timestamp: "Just now",
      };
      setMessages((prev) => [...prev, fallbackMsg]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      <PageHeader
        title="AI Assistant Studio"
        description="Ask questions about volunteer drives, role requirements, and platform guidance."
      />

      {/* Main Chat Box */}
      <Card className="border-slate-200 dark:border-slate-800 shadow-xl overflow-hidden flex flex-col h-[550px]">
        {/* Chat Messages */}
        <div className="flex-1 overflow-y-auto p-4 sm:p-6 space-y-4">
          {messages.map((m) => (
            <div
              key={m.id}
              className={`flex items-start gap-3 ${
                m.sender === "user" ? "flex-row-reverse" : "flex-row"
              }`}
            >
              <div
                className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-xl font-bold text-xs shadow-md ${
                  m.sender === "user"
                    ? "bg-indigo-600 text-white"
                    : "bg-gradient-to-tr from-purple-600 to-indigo-600 text-white"
                }`}
              >
                {m.sender === "user" ? <User className="h-4 w-4" /> : <Bot className="h-4 w-4" />}
              </div>

              <div
                className={`max-w-[80%] rounded-2xl p-4 text-xs leading-relaxed ${
                  m.sender === "user"
                    ? "bg-indigo-600 text-white rounded-tr-none"
                    : "bg-slate-100 dark:bg-slate-800 text-slate-900 dark:text-slate-100 rounded-tl-none border border-slate-200/50 dark:border-slate-700/50"
                }`}
              >
                {m.text}
              </div>
            </div>
          ))}

          {loading && (
            <div className="flex items-center gap-3">
              <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-purple-600 text-white">
                <Bot className="h-4 w-4" />
              </div>
              <div className="rounded-2xl rounded-tl-none bg-slate-100 dark:bg-slate-800 p-4 text-xs text-slate-500 flex items-center gap-2">
                <Spinner size="sm" /> Thinking...
              </div>
            </div>
          )}
        </div>

        {/* Suggested Prompt Pills */}
        <div className="px-4 py-2 bg-slate-50 dark:bg-slate-900/60 border-t border-slate-100 dark:border-slate-800 flex items-center gap-2 overflow-x-auto">
          {suggestedPrompts.map((prompt, idx) => (
            <button
              key={idx}
              onClick={() => handleSend(prompt)}
              className="shrink-0 rounded-full border border-indigo-200 bg-white px-3 py-1 text-[11px] font-semibold text-indigo-700 hover:bg-indigo-50 dark:border-indigo-900 dark:bg-slate-800 dark:text-indigo-300 transition-colors"
            >
              <Sparkles className="inline h-3 w-3 mr-1 text-indigo-500" /> {prompt}
            </button>
          ))}
        </div>

        {/* Input Bar */}
        <div className="p-4 bg-white dark:bg-slate-900 border-t border-slate-200 dark:border-slate-800 flex items-center gap-3">
          <Input
            placeholder="Ask AI anything about volunteering..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleSend()}
            className="flex-1"
          />
          <Button onClick={() => handleSend()} disabled={loading} className="shrink-0">
            <Send className="h-4 w-4" />
          </Button>
        </div>
      </Card>
    </div>
  );
}

export default AIAssistantPage;
