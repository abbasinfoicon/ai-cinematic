"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Textarea } from "@/components/ui/textarea";
import { Progress } from "@/components/ui/progress";
import { api } from "@/lib/api";
import { CinematicGenerationRequest } from "@/types";
import Link from "next/link";

const GENRES = [
  "sad",
  "emotional",
  "realistic",
  "thriller",
  "horror",
  "romantic",
  "adventure",
  "survival",
  "history",
  "mystery",
  "sci-fi",
  "fantasy",
];

export default function CinematicPage() {
  const router = useRouter();
  const [topic, setTopic] = useState("");
  const [genre, setGenre] = useState("");
  const [duration, setDuration] = useState(30);
  const [additionalContext, setAdditionalContext] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [projectId, setProjectId] = useState<string | null>(null);
  const [progress, setProgress] = useState(0);
  const [statusMessage, setStatusMessage] = useState("");

  // Poll for progress if project is generating
  useEffect(() => {
    if (!projectId) return;

    const interval = setInterval(async () => {
      try {
        const status = await api.getCinematicStatus(projectId);
        setProgress(status.progress);
        setStatusMessage(status.statusMessage);

        if (status.status === "completed") {
          clearInterval(interval);
          router.push(`/preview/${projectId}`);
        } else if (status.status === "failed") {
          clearInterval(interval);
          setError(status.error || "Generation failed");
          setLoading(false);
        }
      } catch (err) {
        console.error("Status check error:", err);
      }
    }, 2000); // Poll every 2 seconds

    return () => clearInterval(interval);
  }, [projectId, router]);

  const handleGenerate = async () => {
    if (!topic || !genre) {
      setError("Please fill in topic and genre");
      return;
    }

    if (duration < 10 || duration > 40) {
      setError("Duration must be between 10 and 40 minutes");
      return;
    }

    setLoading(true);
    setError(null);
    setProgress(0);
    setStatusMessage("Starting generation...");

    try {
      const request: CinematicGenerationRequest = {
        topic,
        genre,
        targetDurationMinutes: duration,
        additionalContext: additionalContext || undefined,
      };

      const response = await api.generateCinematicVideo(request);
      setProjectId(response.projectId);
      setStatusMessage(response.message);
    } catch (err: any) {
      console.error("Cinematic generation error:", err);
      const errorMessage =
        err.response?.data?.detail ||
        err.message ||
        "Failed to start generation. Please check your connection and try again.";
      setError(errorMessage);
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
            <Link href="/create">
              <Button variant="ghost">Quick Story</Button>
            </Link>
            <Link href="/characters">
              <Button variant="ghost">Characters</Button>
            </Link>
            <Link href="/projects">
              <Button variant="ghost">My Projects</Button>
            </Link>
          </div>
        </div>
      </nav>

      <main className="container mx-auto px-4 py-16 max-w-3xl">
        <Card>
          <CardHeader>
            <CardTitle>Create Cinematic Video</CardTitle>
            <CardDescription>
              Generate a full 10-40 minute cinematic video with 150-200 scenes. Netflix documentary style.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            <div className="space-y-2">
              <label className="text-sm font-medium">Story Topic</label>
              <Input
                placeholder="e.g., A farmer's struggle during drought, A detective solving a cold case"
                value={topic}
                onChange={(e) => setTopic(e.target.value)}
                disabled={loading}
              />
              <p className="text-xs text-muted-foreground">
                Describe your story idea. Make it emotional, realistic, and cinematic.
              </p>
            </div>

            <div className="space-y-2">
              <label className="text-sm font-medium">Genre</label>
              <select
                className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
                value={genre}
                onChange={(e) => setGenre(e.target.value)}
                disabled={loading}
              >
                <option value="">Select a genre</option>
                {GENRES.map((g) => (
                  <option key={g} value={g}>
                    {g.charAt(0).toUpperCase() + g.slice(1)}
                  </option>
                ))}
              </select>
            </div>

            <div className="space-y-2">
              <label className="text-sm font-medium">Target Duration (minutes)</label>
              <Input
                type="number"
                min={10}
                max={40}
                value={duration}
                onChange={(e) => setDuration(parseInt(e.target.value) || 30)}
                disabled={loading}
              />
              <p className="text-xs text-muted-foreground">
                Choose between 10-40 minutes. Each scene is 8-12 seconds.
              </p>
            </div>

            <div className="space-y-2">
              <label className="text-sm font-medium">Additional Context (Optional)</label>
              <Textarea
                placeholder="Add any additional details, themes, or requirements for your story..."
                value={additionalContext}
                onChange={(e) => setAdditionalContext(e.target.value)}
                disabled={loading}
                rows={4}
              />
            </div>

            {error && <div className="text-sm text-destructive bg-destructive/10 p-3 rounded">{error}</div>}

            {loading && projectId && (
              <div className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span>{statusMessage || "Processing..."}</span>
                  <span>{progress}%</span>
                </div>
                <Progress value={progress} />
              </div>
            )}

            <Button onClick={handleGenerate} disabled={loading} className="w-full" size="lg">
              {loading ? "Generating Cinematic Video..." : "Generate Cinematic Video"}
            </Button>

            <div className="text-xs text-muted-foreground space-y-1">
              <p>✨ This will generate:</p>
              <ul className="list-disc list-inside space-y-1 ml-2">
                <li>Full narrative story (150-200 scenes)</li>
                <li>Character images (auto-generated if missing)</li>
                <li>Voice-over narration and dialogue</li>
                <li>Scene videos with cinematic effects</li>
                <li>Final 1080p YouTube-ready video</li>
              </ul>
            </div>
          </CardContent>
        </Card>
      </main>
    </div>
  );
}
