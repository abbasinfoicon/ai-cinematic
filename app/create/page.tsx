"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Textarea } from "@/components/ui/textarea";
import { api } from "@/lib/api";
import { useStore } from "@/store/useStore";
import { StoryGenerationRequest } from "@/types";
import Link from "next/link";

const GENRES = [
  "thriller",
  "horror",
  "romantic",
  "sad",
  "adventure",
  "survival",
  "history",
  "mystery",
  "sci-fi",
  "fantasy",
];

export default function CreateStoryPage() {
  const router = useRouter();
  const { addStory, addProject } = useStore();
  const [topic, setTopic] = useState("");
  const [genre, setGenre] = useState("");
  const [length, setLength] = useState<"short" | "long">("short");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleGenerate = async () => {
    if (!topic || !genre) {
      setError("Please fill in all fields");
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const request: StoryGenerationRequest = { topic, genre, length };
      const story = await api.generateStory(request);

      addStory(story);

      // Create project
      const project = await api.createProject(story.id);
      addProject(project);

      router.push(`/preview/${project.id}`);
    } catch (err: any) {
      console.error("Story generation error:", err);
      const errorMessage =
        err.response?.data?.detail ||
        err.message ||
        (err.response?.status === 404
          ? "Backend server not found. Make sure the backend is running on port 8000"
          : err.response?.status === 500
          ? "Server error. Check backend logs for details"
          : "Failed to generate story. Please check your connection and try again.");
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-background">
      <nav className="border-b">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <Link href="/">
            <h1 className="text-2xl font-bold">AI Cinematic</h1>
          </Link>
          <div className="flex gap-4">
            <Link href="/characters">
              <Button variant="ghost">Characters</Button>
            </Link>
            <Link href="/projects">
              <Button variant="ghost">My Projects</Button>
            </Link>
          </div>
        </div>
      </nav>

      <main className="container mx-auto px-4 py-16 max-w-2xl">
        <Card>
          <CardHeader>
            <CardTitle>Create New Story</CardTitle>
            <CardDescription>Generate an AI-powered cinematic story</CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            <div className="space-y-2">
              <label className="text-sm font-medium">Story Topic</label>
              <Input
                placeholder="e.g., A detective solving a mysterious case"
                value={topic}
                onChange={(e) => setTopic(e.target.value)}
                disabled={loading}
              />
            </div>

            <div className="space-y-2">
              <label className="text-sm font-medium">Genre</label>
              <Select value={genre} onChange={(e) => setGenre(e.target.value)} disabled={loading}>
                <option value="">Select a genre</option>
                {GENRES.map((g) => (
                  <option key={g} value={g}>
                    {g.charAt(0).toUpperCase() + g.slice(1)}
                  </option>
                ))}
              </Select>
            </div>

            <div className="space-y-2">
              <label className="text-sm font-medium">Story Length</label>
              <Select value={length} onChange={(e) => setLength(e.target.value as any)} disabled={loading}>
                <option value="short">Short (3-5 scenes)</option>
                <option value="long">Long (8-12 scenes)</option>
              </Select>
            </div>

            {error && <div className="text-sm text-destructive">{error}</div>}

            <Button onClick={handleGenerate} disabled={loading} className="w-full">
              {loading ? "Generating Story..." : "Generate Story"}
            </Button>
          </CardContent>
        </Card>
      </main>
    </div>
  );
}
