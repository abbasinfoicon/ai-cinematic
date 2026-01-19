"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { Textarea } from "@/components/ui/textarea";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { api } from "@/lib/api";
import { ChevronDown, ChevronUp, Sparkles } from "lucide-react";

export default function FlowHomePage() {
  const router = useRouter();
  const [prompt, setPrompt] = useState("");
  const [isGenerating, setIsGenerating] = useState(false);
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [genre, setGenre] = useState("cinematic");
  const [mood, setMood] = useState("neutral");
  const [length, setLength] = useState("medium");
  const [style, setStyle] = useState("cinematic");

  const handleCreate = async () => {
    if (!prompt.trim()) return;

    setIsGenerating(true);
    try {
      // Use Flow-style pipeline API
      const response = await api.createFromPrompt({
        prompt: prompt,
        genre: genre as any,
        mood: mood as any,
        style: style as any,
        targetDurationMinutes: length === "short" ? 10 : length === "medium" ? 20 : 30,
      });

      // Redirect to preview/refine page
      router.push(`/flow/preview/${response.projectId}`);
    } catch (err: any) {
      console.error("Generation error:", err);
      alert(err.response?.data?.detail || "Failed to create video");
    } finally {
      setIsGenerating(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-800 flex items-center justify-center p-4">
      <div className="w-full max-w-4xl">
        {/* Main Prompt Area - Flow-like */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center gap-2 mb-4">
            <Sparkles className="h-8 w-8 text-gray-400" />
            <h1 className="text-4xl font-light text-gray-900 dark:text-gray-100">
              Create Cinematic Video
            </h1>
          </div>
          <p className="text-gray-500 dark:text-gray-400 text-lg">
            Describe the video you want to create...
          </p>
        </div>

        {/* Large Prompt Input */}
        <Card className="p-6 mb-4 border-0 shadow-lg">
          <Textarea
            placeholder="A farmer's struggle during drought. The story follows Ramesh, a middle-aged farmer, as he faces the worst drought in decades. His crops wither, his family worries, but he refuses to give up hope..."
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            className="min-h-[200px] text-lg border-0 focus:ring-0 resize-none bg-transparent p-0"
            disabled={isGenerating}
          />
        </Card>

        {/* Advanced Controls (Collapsed by Default) */}
        <div className="mb-6">
          <Button
            variant="ghost"
            onClick={() => setShowAdvanced(!showAdvanced)}
            className="text-gray-500 hover:text-gray-700"
          >
            {showAdvanced ? (
              <>
                <ChevronUp className="h-4 w-4 mr-2" />
                Hide Options
              </>
            ) : (
              <>
                <ChevronDown className="h-4 w-4 mr-2" />
                Show Options
              </>
            )}
          </Button>

          {showAdvanced && (
            <div className="mt-4 grid grid-cols-2 md:grid-cols-4 gap-4">
              <div>
                <label className="text-sm text-gray-500 mb-1 block">Genre</label>
                <select
                  className="w-full rounded-md border border-gray-300 bg-white px-3 py-2 text-sm"
                  value={genre}
                  onChange={(e) => setGenre(e.target.value)}
                >
                  <option value="cinematic">Cinematic</option>
                  <option value="sad">Sad</option>
                  <option value="emotional">Emotional</option>
                  <option value="realistic">Realistic</option>
                  <option value="documentary">Documentary</option>
                </select>
              </div>

              <div>
                <label className="text-sm text-gray-500 mb-1 block">Mood</label>
                <select
                  className="w-full rounded-md border border-gray-300 bg-white px-3 py-2 text-sm"
                  value={mood}
                  onChange={(e) => setMood(e.target.value)}
                >
                  <option value="neutral">Neutral</option>
                  <option value="melancholic">Melancholic</option>
                  <option value="hopeful">Hopeful</option>
                  <option value="tense">Tense</option>
                  <option value="peaceful">Peaceful</option>
                </select>
              </div>

              <div>
                <label className="text-sm text-gray-500 mb-1 block">Length</label>
                <select
                  className="w-full rounded-md border border-gray-300 bg-white px-3 py-2 text-sm"
                  value={length}
                  onChange={(e) => setLength(e.target.value)}
                >
                  <option value="short">Short (10 min)</option>
                  <option value="medium">Medium (20 min)</option>
                  <option value="long">Long (30 min)</option>
                </select>
              </div>

              <div>
                <label className="text-sm text-gray-500 mb-1 block">Style</label>
                <select
                  className="w-full rounded-md border border-gray-300 bg-white px-3 py-2 text-sm"
                  value={style}
                  onChange={(e) => setStyle(e.target.value)}
                >
                  <option value="cinematic">Cinematic</option>
                  <option value="documentary">Documentary</option>
                  <option value="artistic">Artistic</option>
                  <option value="realistic">Realistic</option>
                </select>
              </div>
            </div>
          )}
        </div>

        {/* Create Button */}
        <div className="flex justify-center">
          <Button
            onClick={handleCreate}
            disabled={!prompt.trim() || isGenerating}
            size="lg"
            className="px-12 py-6 text-lg font-normal bg-gray-900 hover:bg-gray-800 text-white"
          >
            {isGenerating ? "Creating..." : "Create Video"}
          </Button>
        </div>

        {/* Subtle Hint */}
        {!prompt && (
          <p className="text-center text-gray-400 text-sm mt-8">
            Write your story, describe a scene, or paste a script. The AI will understand and create a cinematic video.
          </p>
        )}
      </div>
    </div>
  );
}
