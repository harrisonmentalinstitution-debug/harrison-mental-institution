"use client";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Send } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { toast } from "sonner";

import { api, apiError } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { cn, formatDateTime, initials } from "@/lib/utils";

interface Participant {
  id: number;
  first_name: string;
  last_name: string;
}
interface Message {
  id: number;
  sender_id: number;
  body: string | null;
  ciphertext: string;
  created_at: string;
}
interface Conversation {
  id: number;
  subject: string;
  last_message_at: string | null;
  participants: Participant[];
  messages?: Message[];
}

export function MessagingCenter() {
  const qc = useQueryClient();
  const me = useAuth((s) => s.user);
  const [activeId, setActiveId] = useState<number | null>(null);
  const [text, setText] = useState("");
  const scrollRef = useRef<HTMLDivElement>(null);

  const { data: conversations = [] } = useQuery({
    queryKey: ["conversations"],
    queryFn: async () => (await api.get<Conversation[]>("/messaging/conversations")).data,
    refetchInterval: 15000,
  });

  useEffect(() => {
    if (!activeId && conversations.length) setActiveId(conversations[0].id);
  }, [conversations, activeId]);

  const { data: active } = useQuery({
    queryKey: ["conversation", activeId],
    queryFn: async () =>
      (await api.get<Conversation>(`/messaging/conversations/${activeId}`)).data,
    enabled: !!activeId,
    refetchInterval: 8000,
  });

  useEffect(() => {
    if (activeId) api.post(`/messaging/conversations/${activeId}/read`).catch(() => {});
    requestAnimationFrame(() => scrollRef.current?.scrollTo(0, scrollRef.current.scrollHeight));
  }, [active, activeId]);

  const send = useMutation({
    mutationFn: () =>
      api.post(`/messaging/conversations/${activeId}/messages`, { body: text, is_encrypted: false }),
    onSuccess: () => {
      setText("");
      qc.invalidateQueries({ queryKey: ["conversation", activeId] });
      qc.invalidateQueries({ queryKey: ["conversations"] });
    },
    onError: (e) => toast.error(apiError(e)),
  });

  function otherName(c: Conversation) {
    const other = c.participants.find((p) => p.id !== me?.id) ?? c.participants[0];
    return other ? `${other.first_name} ${other.last_name}` : c.subject;
  }

  return (
    <div className="grid h-[calc(100vh-11rem)] grid-cols-1 gap-4 md:grid-cols-[18rem_1fr]">
      <div className="card overflow-y-auto p-2">
        {conversations.length === 0 && (
          <p className="p-4 text-sm text-slate-500">No conversations yet.</p>
        )}
        {conversations.map((c) => (
          <button
            key={c.id}
            onClick={() => setActiveId(c.id)}
            className={cn(
              "flex w-full items-center gap-3 rounded-xl p-3 text-left transition",
              activeId === c.id ? "bg-brand-50 dark:bg-white/5" : "hover:bg-cloud-100 dark:hover:bg-white/5",
            )}
          >
            <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-brand-800 text-xs font-semibold text-white">
              {initials(otherName(c).split(" ")[0], otherName(c).split(" ")[1])}
            </span>
            <span className="min-w-0 flex-1">
              <span className="block truncate text-sm font-medium text-brand-900 dark:text-white">
                {otherName(c)}
              </span>
              <span className="block truncate text-xs text-slate-400">{c.subject}</span>
            </span>
          </button>
        ))}
      </div>

      <div className="card flex flex-col p-0">
        {active ? (
          <>
            <div className="border-b border-cloud-200 px-5 py-3 dark:border-slate-800">
              <p className="font-semibold text-brand-900 dark:text-white">{otherName(active)}</p>
              <p className="text-xs text-slate-400">{active.subject}</p>
            </div>
            <div ref={scrollRef} className="flex-1 space-y-3 overflow-y-auto p-5">
              {active.messages?.map((m) => (
                <div
                  key={m.id}
                  className={cn(
                    "max-w-[75%] rounded-2xl px-4 py-2.5 text-sm",
                    m.sender_id === me?.id
                      ? "ml-auto bg-brand-800 text-white"
                      : "bg-cloud-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200",
                  )}
                >
                  <p>{m.body ?? "[encrypted message]"}</p>
                  <p className={cn("mt-1 text-[10px]", m.sender_id === me?.id ? "text-white/60" : "text-slate-400")}>
                    {formatDateTime(m.created_at)}
                  </p>
                </div>
              ))}
            </div>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                if (text.trim()) send.mutate();
              }}
              className="flex items-center gap-2 border-t border-cloud-200 p-3 dark:border-slate-800"
            >
              <input
                value={text}
                onChange={(e) => setText(e.target.value)}
                placeholder="Type a secure message…"
                className="input"
              />
              <button type="submit" className="btn-accent" disabled={send.isPending}>
                <Send className="h-4 w-4" />
              </button>
            </form>
          </>
        ) : (
          <div className="flex flex-1 items-center justify-center text-sm text-slate-400">
            Select a conversation to start messaging.
          </div>
        )}
      </div>
    </div>
  );
}
