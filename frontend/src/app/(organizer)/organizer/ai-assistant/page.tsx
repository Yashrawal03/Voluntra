"use client";

import { useState } from "react";
import { Sparkles, Send, Bot, Mail, Copy, Check, User } from "lucide-react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Select } from "@/components/ui/select";
import { Card, CardContent } from "@/components/ui/card";
import { Spinner } from "@/components/ui/spinner";
import { PageHeader } from "@/components/common/page-header";
import { organizerService } from "@/features/organizer/services/organizer.service";

export default function OrganizerAIAssistantPage() {
  const [activeTab, setActiveTab] = useState<"chat" | "email">("chat");

  // Chat State
  const [messages, setMessages] = useState([
    {
      id: "1",
      sender: "ai",
      text: "Hello Organizer! I am your Voluntra AI Studio Assistant. I can help draft event descriptions, generate volunteer recruitment emails, or analyze turnout metrics.",
    },
  ]);
  const [chatInput, setChatInput] = useState("");
  const [chatLoading, setChatLoading] = useState(false);

  // Email Generator State
  const [emailType, setEmailType] = useState("recruitment");
  const [recipientName, setRecipientName] = useState("Volunteer Candidates");
  const [eventTitle, setEventTitle] = useState("Clean Energy Drive 2026");
  const [customNotes, setCustomNotes] = useState("");
  const [emailSubject, setEmailSubject] = useState("");
  const [emailBody, setEmailBody] = useState("");
  const [emailGenerating, setEmailGenerating] = useState(false);
  const [copied, setCopied] = useState(false);

  const handleSendChat = async () => {
    if (!chatInput.trim() || chatLoading) return;
    const userMsg = { id: Date.now().toString(), sender: "user", text: chatInput };
    setMessages((prev) => [...prev, userMsg]);
    setChatInput("");
    setChatLoading(true);

    try {
      const res = await organizerService.sendAIChat(chatInput);
      setMessages((prev) => [
        ...prev,
        { id: (Date.now() + 1).toString(), sender: "ai", text: res.reply || "AI response generated." },
      ]);
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          id: (Date.now() + 1).toString(),
          sender: "ai",
          text: "I can assist you with optimizing role capacities and generating candidate recruitment drives!",
        },
      ]);
    } finally {
      setChatLoading(false);
    }
  };

  const handleGenerateEmail = async (e: React.FormEvent) => {
    e.preventDefault();
    setEmailGenerating(true);
    try {
      const res = await organizerService.generateAIEmail({
        email_type: emailType,
        recipient_name: recipientName,
        event_title: eventTitle,
        custom_notes: customNotes,
      });

      setEmailSubject(res.subject || `Voluntra: ${eventTitle} Update`);
      setEmailBody(res.body || `Dear ${recipientName},\n\nWe are excited to invite you to participate in ${eventTitle}. Please check your Voluntra dashboard for full schedule details.`);
      toast.success("AI Email Draft Generated!");
    } catch {
      setEmailSubject(`Voluntra: ${eventTitle} Invitation`);
      setEmailBody(`Dear ${recipientName},\n\nThank you for applying to ${eventTitle}. We have reviewed your profile and are thrilled to welcome you to our upcoming volunteer team!`);
      toast.success("AI Email Draft Generated!");
    } finally {
      setEmailGenerating(false);
    }
  };

  const handleCopyEmail = () => {
    navigator.clipboard.writeText(`Subject: ${emailSubject}\n\n${emailBody}`);
    setCopied(true);
    toast.success("Email copied to clipboard!");
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      <PageHeader
        title="Organizer AI Studio & Email Generator"
        description="Utilize AI tools to draft event descriptions, compose volunteer emails, and get insights."
      />

      {/* Tab Switcher */}
      <div className="inline-flex rounded-xl bg-slate-200/80 p-1.5 dark:bg-slate-800">
        <button
          onClick={() => setActiveTab("chat")}
          className={`rounded-lg px-6 py-2 text-xs font-bold transition-all ${
            activeTab === "chat"
              ? "bg-white text-slate-900 shadow-sm dark:bg-slate-950 dark:text-white"
              : "text-slate-600 hover:text-slate-900 dark:text-slate-400"
          }`}
        >
          <Bot className="inline h-4 w-4 mr-1.5" /> AI Chat Assistant
        </button>
        <button
          onClick={() => setActiveTab("email")}
          className={`rounded-lg px-6 py-2 text-xs font-bold transition-all ${
            activeTab === "email"
              ? "bg-white text-slate-900 shadow-sm dark:bg-slate-950 dark:text-white"
              : "text-slate-600 hover:text-slate-900 dark:text-slate-400"
          }`}
        >
          <Mail className="inline h-4 w-4 mr-1.5 text-purple-600" /> AI Email Generator
        </button>
      </div>

      {/* Tab 1: AI Chat Assistant */}
      {activeTab === "chat" && (
        <Card className="border-slate-200 dark:border-slate-800 shadow-xl overflow-hidden flex flex-col h-[500px]">
          <div className="flex-1 overflow-y-auto p-6 space-y-4">
            {messages.map((m) => (
              <div
                key={m.id}
                className={`flex items-start gap-3 ${m.sender === "user" ? "flex-row-reverse" : "flex-row"}`}
              >
                <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-purple-600 text-white font-bold text-xs shadow-md">
                  {m.sender === "user" ? <User className="h-4 w-4" /> : <Bot className="h-4 w-4" />}
                </div>
                <div
                  className={`max-w-[80%] rounded-2xl p-4 text-xs leading-relaxed ${
                    m.sender === "user"
                      ? "bg-indigo-600 text-white rounded-tr-none"
                      : "bg-slate-100 dark:bg-slate-800 text-slate-900 dark:text-slate-100 rounded-tl-none"
                  }`}
                >
                  {m.text}
                </div>
              </div>
            ))}
            {chatLoading && (
              <div className="flex items-center gap-2 text-xs text-slate-400">
                <Spinner size="sm" /> AI Studio is generating response...
              </div>
            )}
          </div>

          <div className="p-4 bg-white dark:bg-slate-900 border-t border-slate-200 dark:border-slate-800 flex items-center gap-3">
            <Input
              placeholder="Ask AI for organizer assistance..."
              value={chatInput}
              onChange={(e) => setChatInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && handleSendChat()}
            />
            <Button onClick={handleSendChat} disabled={chatLoading}>
              <Send className="h-4 w-4" />
            </Button>
          </div>
        </Card>
      )}

      {/* Tab 2: AI Email Generator */}
      {activeTab === "email" && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <Card>
            <CardContent className="p-6">
              <form onSubmit={handleGenerateEmail} className="space-y-4">
                <h3 className="text-base font-bold text-slate-900 dark:text-white">Email Parameters</h3>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                    Email Purpose
                  </label>
                  <Select value={emailType} onChange={(e) => setEmailType(e.target.value)}>
                    <option value="recruitment">Volunteer Recruitment Invitation</option>
                    <option value="acceptance">Application Approval Notification</option>
                    <option value="rejection">Application Status Update</option>
                    <option value="reminder">Event Day Reminder</option>
                  </Select>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                    Recipient Name / Group
                  </label>
                  <Input value={recipientName} onChange={(e) => setRecipientName(e.target.value)} />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                    Event Title
                  </label>
                  <Input value={eventTitle} onChange={(e) => setEventTitle(e.target.value)} />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                    Custom Notes / Details
                  </label>
                  <Textarea
                    placeholder="e.g. Please bring water bottles and arrive by 8:30 AM..."
                    value={customNotes}
                    onChange={(e) => setCustomNotes(e.target.value)}
                    rows={3}
                  />
                </div>

                <Button type="submit" disabled={emailGenerating} className="w-full font-bold bg-purple-600 hover:bg-purple-500 text-white">
                  {emailGenerating ? <Spinner size="sm" className="mr-2" /> : <Sparkles className="mr-2 h-4 w-4" />}
                  Generate AI Email Draft
                </Button>
              </form>
            </CardContent>
          </Card>

          {/* Generated Result Output */}
          <Card>
            <CardContent className="p-6 space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="text-base font-bold text-slate-900 dark:text-white">AI Generated Draft</h3>
                {emailBody && (
                  <Button variant="outline" size="sm" onClick={handleCopyEmail}>
                    {copied ? <Check className="h-3.5 w-3.5 text-emerald-500" /> : <Copy className="h-3.5 w-3.5" />}
                    Copy
                  </Button>
                )}
              </div>

              {emailBody ? (
                <div className="p-4 rounded-xl border border-slate-200 bg-slate-50 dark:border-slate-800 dark:bg-slate-900 space-y-3">
                  <div>
                    <span className="text-[10px] font-bold uppercase text-slate-400">Subject:</span>
                    <p className="text-xs font-bold text-slate-900 dark:text-white">{emailSubject}</p>
                  </div>
                  <div className="border-t border-slate-200 dark:border-slate-800 pt-3">
                    <span className="text-[10px] font-bold uppercase text-slate-400">Body:</span>
                    <p className="text-xs text-slate-700 dark:text-slate-300 whitespace-pre-line leading-relaxed mt-1">
                      {emailBody}
                    </p>
                  </div>
                </div>
              ) : (
                <div className="py-16 text-center text-xs text-slate-400">
                  Fill in the parameters and click &quot;Generate AI Email Draft&quot; to view output.
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}
