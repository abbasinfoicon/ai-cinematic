"use client";

import { useState, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Textarea } from "@/components/ui/textarea";
import { api } from "@/lib/api";
import { useStore } from "@/store/useStore";
import { Project } from "@/types";
import { Play, Download, RefreshCw, ArrowLeft, Share2, Copy } from "lucide-react";
import ReactPlayer from "react-player";

export default function PreviewPage() {
  const params = useParams();
  const router = useRouter();
  const projectId = params.id as string;
  const { projects, updateProject, setCurrentProject } = useStore();
  const [project, setProject] = useState<Project | null>(null);
  const [loading, setLoading] = useState(true);
  const [rendering, setRendering] = useState(false);
  const [progress, setProgress] = useState(0);
  const [videoError, setVideoError] = useState<string | null>(null);

  useEffect(() => {
    loadProject();
    if (project?.status === "rendering") {
      startProgressPolling();
    }
  }, [projectId]);

  const loadProject = async () => {
    try {
      const proj = await api.getProject(projectId);
      setProject(proj);
      setCurrentProject(proj);
      updateProject(proj.id, proj);
    } catch (err) {
      console.error("Failed to load project", err);
    } finally {
      setLoading(false);
    }
  };

  const startProgressPolling = () => {
    const interval = setInterval(async () => {
      try {
        const { progress: currentProgress, status, error } = await api.getRenderProgress(projectId);
        setProgress(currentProgress);
        if (error) {
          setVideoError(`Rendering error: ${error}`);
        }
        if (status === "completed" || status === "failed") {
          clearInterval(interval);
          loadProject();
        }
      } catch (err) {
        console.error("Failed to get progress", err);
      }
    }, 2000);

    return () => clearInterval(interval);
  };

  const handleStartRender = async () => {
    setRendering(true);
    try {
      const updated = await api.startRender(projectId);
      setProject(updated);
      updateProject(updated.id, updated);
      startProgressPolling();
    } catch (err) {
      console.error("Failed to start render", err);
    } finally {
      setRendering(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <p className="text-muted-foreground">Loading project...</p>
      </div>
    );
  }

  if (!project) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <div className="text-center">
          <p className="text-muted-foreground mb-4">Project not found</p>
          <Link href="/projects">
            <Button>Back to Projects</Button>
          </Link>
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
              <Button variant="ghost">
                <ArrowLeft className="h-4 w-4 mr-2" />
                Back
              </Button>
            </Link>
          </div>
        </div>
      </nav>

      <main className="container mx-auto px-4 py-16">
        <div className="mb-8">
          <h2 className="text-3xl font-bold mb-2">{project.story.title}</h2>
          <p className="text-muted-foreground">{project.story.genre} • {project.story.topic}</p>
        </div>

        <Tabs defaultValue="preview">
          <TabsList>
            <TabsTrigger value="preview">Video Preview</TabsTrigger>
            <TabsTrigger value="story">Story Editor</TabsTrigger>
            <TabsTrigger value="scenes">Scenes</TabsTrigger>
          </TabsList>

          <TabsContent value="preview">
            <Card>
              <CardHeader>
                <CardTitle>Video Preview</CardTitle>
                <CardDescription>Render and preview your cinematic video</CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                {project.status === "rendering" && (
                  <div className="space-y-2">
                    <div className="flex justify-between text-sm">
                      <span>Rendering video...</span>
                      <span>{progress}%</span>
                    </div>
                    <Progress value={progress} />
                  </div>
                )}

                {project.videoUrl ? (
                  <div className="space-y-2">
                    {videoError && (
                      <div className="text-sm text-destructive bg-destructive/10 p-2 rounded">
                        {videoError}
                      </div>
                    )}
                    <div className="aspect-video bg-black rounded-lg overflow-hidden">
                      <ReactPlayer
                        url={project.videoUrl}
                        controls
                        width="100%"
                        height="100%"
                        config={{
                          file: {
                            attributes: {
                              controlsList: "nodownload",
                            },
                          },
                        }}
                        onError={(e) => {
                          console.error("Video player error:", e);
                          setVideoError("Failed to load video. URL: " + project.videoUrl);
                        }}
                      />
                    </div>
                    <div className="text-xs text-muted-foreground">
                      Video URL: {project.videoUrl}
                    </div>
                  </div>
                ) : (
                  <div className="aspect-video bg-muted rounded-lg flex items-center justify-center">
                    <div className="text-center">
                      <p className="text-muted-foreground mb-4">No video rendered yet</p>
                      <Button onClick={handleStartRender} disabled={rendering}>
                        {rendering ? (
                          <>
                            <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
                            Starting Render...
                          </>
                        ) : (
                          <>
                            <Play className="h-4 w-4 mr-2" />
                            Start Render
                          </>
                        )}
                      </Button>
                    </div>
                  </div>
                )}

                {project.videoUrl && (
                  <div className="flex gap-2 flex-wrap">
                    <Button asChild>
                      <a href={project.videoUrl} download className="flex items-center">
                        <Download className="h-4 w-4 mr-2" />
                        Download Video
                      </a>
                    </Button>
                    <Button
                      variant="outline"
                      onClick={async () => {
                        const shareUrl = window.location.href;
                        try {
                          if (navigator.share) {
                            await navigator.share({
                              title: project.story.title,
                              text: `Check out this cinematic video: ${project.story.title}`,
                              url: shareUrl,
                            });
                          } else {
                            await navigator.clipboard.writeText(shareUrl);
                            alert("Link copied to clipboard!");
                          }
                        } catch (err) {
                          // Fallback: copy to clipboard
                          try {
                            await navigator.clipboard.writeText(shareUrl);
                            alert("Link copied to clipboard!");
                          } catch (e) {
                            console.error("Failed to share:", e);
                          }
                        }
                      }}
                    >
                      <Share2 className="h-4 w-4 mr-2" />
                      Share
                    </Button>
                    <Button variant="outline" onClick={handleStartRender} disabled={rendering}>
                      <RefreshCw className="h-4 w-4 mr-2" />
                      Re-render
                    </Button>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="story">
            <Card>
              <CardHeader>
                <CardTitle>Story Editor</CardTitle>
                <CardDescription>Edit your story content</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Title</label>
                    <Textarea value={project.story.title} readOnly className="min-h-[60px]" />
                  </div>
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Topic</label>
                    <Textarea value={project.story.topic} readOnly className="min-h-[60px]" />
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="scenes">
            <div className="space-y-4">
              {project.story.scenes.map((scene, index) => (
                <Card key={scene.id}>
                  <CardHeader>
                    <CardTitle>Scene {scene.sceneNumber}</CardTitle>
                    <CardDescription>{scene.description}</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-4">
                      <div>
                        <h4 className="font-medium mb-2">Visual Description</h4>
                        <p className="text-sm text-muted-foreground">{scene.visualDescription}</p>
                      </div>
                      {scene.dialogue.length > 0 && (
                        <div>
                          <h4 className="font-medium mb-2">Dialogue</h4>
                          <div className="space-y-2">
                            {scene.dialogue.map((dialogue, idx) => (
                              <div key={idx} className="text-sm">
                                <span className="font-medium">{dialogue.characterName}:</span>{" "}
                                <span className="text-muted-foreground">{dialogue.text}</span>
                                {dialogue.emotion && (
                                  <span className="ml-2 text-xs text-muted-foreground">
                                    [{dialogue.emotion}]
                                  </span>
                                )}
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>
        </Tabs>
      </main>
    </div>
  );
}
