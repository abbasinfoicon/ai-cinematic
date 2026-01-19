"use client";

import { useState, useEffect } from "react";
import { useParams } from "next/navigation";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { api } from "@/lib/api";
import { StoryScene } from "@/types";
import Link from "next/link";
import { Button } from "@/components/ui/button";

export default function ScenesPage() {
  const params = useParams();
  const storyId = params.id as string;
  const [scenes, setScenes] = useState<StoryScene[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (storyId) {
      loadScenes();
    }
  }, [storyId]);

  const loadScenes = async () => {
    try {
      setLoading(true);
      const data = await api.getStoryScenes(storyId);
      setScenes(data.scenes);
    } catch (err: any) {
      console.error("Failed to load scenes:", err);
      setError(err.response?.data?.detail || "Failed to load scenes");
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <div className="text-center">
          <p className="text-muted-foreground">Loading scenes...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-background">
        <div className="container mx-auto px-4 py-16">
          <Card>
            <CardContent className="pt-6">
              <p className="text-destructive">{error}</p>
              <Link href="/projects">
                <Button className="mt-4">Back to Projects</Button>
              </Link>
            </CardContent>
          </Card>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background">
      <nav className="border-b">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <Link href="/">
            <h1 className="text-2xl font-bold">AI Cinematic</h1>
          </Link>
          <div className="flex gap-4">
            <Link href="/projects">
              <Button variant="ghost">My Projects</Button>
            </Link>
          </div>
        </div>
      </nav>

      <main className="container mx-auto px-4 py-8">
        <div className="mb-6">
          <h2 className="text-2xl font-bold mb-2">Story Scenes</h2>
          <p className="text-muted-foreground">
            {scenes.length} scenes total
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {scenes.map((scene) => (
            <Card key={scene.sceneNumber} className="hover:shadow-lg transition-shadow">
              <CardHeader>
                <CardTitle className="text-lg">
                  {scene.title || `Scene ${scene.sceneNumber}`}
                </CardTitle>
                <CardDescription>
                  Scene {scene.sceneNumber} • {scene.duration || 10}s
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-3">
                <div>
                  <p className="text-sm text-muted-foreground mb-1">Description</p>
                  <p className="text-sm">{scene.description}</p>
                </div>

                {scene.cinematicPrompt && (
                  <div>
                    <p className="text-sm text-muted-foreground mb-1">Cinematic</p>
                    <p className="text-sm italic">{scene.cinematicPrompt}</p>
                  </div>
                )}

                {scene.cameraAngle && (
                  <div className="flex gap-2 flex-wrap">
                    <span className="text-xs bg-muted px-2 py-1 rounded">
                      {scene.cameraAngle}
                    </span>
                    {scene.lighting && (
                      <span className="text-xs bg-muted px-2 py-1 rounded">
                        {scene.lighting}
                      </span>
                    )}
                    {scene.mood && (
                      <span className="text-xs bg-muted px-2 py-1 rounded">
                        {scene.mood}
                      </span>
                    )}
                  </div>
                )}

                {scene.dialogue && scene.dialogue.length > 0 && (
                  <div>
                    <p className="text-sm text-muted-foreground mb-1">Dialogue</p>
                    {scene.dialogue.map((d, idx) => (
                      <p key={idx} className="text-sm">
                        <span className="font-medium">{d.characterName}:</span> {d.text}
                      </p>
                    ))}
                  </div>
                )}

                {scene.narration && (
                  <div>
                    <p className="text-sm text-muted-foreground mb-1">Narration</p>
                    <p className="text-sm italic">{scene.narration}</p>
                  </div>
                )}
              </CardContent>
            </Card>
          ))}
        </div>
      </main>
    </div>
  );
}
