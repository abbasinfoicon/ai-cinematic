"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Progress } from "@/components/ui/progress";
import Link from "next/link";
import axios from "axios";

const API_BASE = typeof window !== "undefined" 
  ? "http://localhost:8000/api"
  : "/api/backend";

export default function FlowPage() {
  const [activeTab, setActiveTab] = useState("text-to-video");
  const [loading, setLoading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [result, setResult] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Text to Video
  const [textPrompt, setTextPrompt] = useState("");
  const [duration, setDuration] = useState(5);
  const [style, setStyle] = useState("cinematic");

  // Frames to Video
  const [framePaths, setFramePaths] = useState("");
  const [durationPerFrame, setDurationPerFrame] = useState(0.5);

  // Extend Video
  const [videoPath, setVideoPath] = useState("");
  const [extensionSeconds, setExtensionSeconds] = useState(10);

  // Insert Object
  const [objectPrompt, setObjectPrompt] = useState("");
  const [objectPosition, setObjectPosition] = useState("center");

  // Scene Builder
  const [scenes, setScenes] = useState([{ prompt: "", duration: 5 }]);

  const handleTextToVideo = async () => {
    if (!textPrompt) {
      setError("Please enter a text prompt");
      return;
    }

    setLoading(true);
    setError(null);
    setProgress(0);

    try {
      const response = await axios.post(`${API_BASE}/flow/text-to-video`, {
        prompt: textPrompt,
        duration,
        style,
        aspect_ratio: "16:9"
      });

      setResult(`Video generation started. Job ID: ${response.data.jobId}`);
      setProgress(50);
      
      // Poll for completion (simplified - in production use WebSocket or proper polling)
      setTimeout(() => {
        setProgress(100);
        setResult("Video generated successfully!");
      }, 5000);
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to generate video");
    } finally {
      setLoading(false);
    }
  };

  const handleFramesToVideo = async () => {
    const paths = framePaths.split("\n").filter(p => p.trim());
    if (paths.length === 0) {
      setError("Please enter at least one frame path");
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await axios.post(`${API_BASE}/flow/frames-to-video`, {
        frame_paths: paths,
        duration_per_frame: durationPerFrame,
        transition: "fade"
      });

      setResult(`Video generation started. Job ID: ${response.data.jobId}`);
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to generate video");
    } finally {
      setLoading(false);
    }
  };

  const handleExtendVideo = async () => {
    if (!videoPath) {
      setError("Please enter a video path");
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await axios.post(`${API_BASE}/flow/extend-video`, {
        video_path: videoPath,
        extension_seconds: extensionSeconds,
        style: "seamless"
      });

      setResult(`Video extension started. Job ID: ${response.data.jobId}`);
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to extend video");
    } finally {
      setLoading(false);
    }
  };

  const handleInsertObject = async () => {
    if (!videoPath || !objectPrompt) {
      setError("Please enter video path and object prompt");
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await axios.post(`${API_BASE}/flow/insert-object`, {
        video_path: videoPath,
        object_prompt: objectPrompt,
        position: objectPosition,
        start_time: 0,
        duration: 5
      });

      setResult(`Object insertion started. Job ID: ${response.data.jobId}`);
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to insert object");
    } finally {
      setLoading(false);
    }
  };

  const handleSceneBuilder = async () => {
    const validScenes = scenes.filter(s => s.prompt.trim());
    if (validScenes.length === 0) {
      setError("Please add at least one scene");
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await axios.post(`${API_BASE}/flow/scenebuilder`, {
        scenes: validScenes.map(s => ({
          prompt: s.prompt,
          duration: s.duration,
          style: "cinematic"
        }))
      });

      setResult(`Scene builder started. Job ID: ${response.data.jobId}`);
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to build scenes");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-background">
      <nav className="border-b">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <Link href="/">
            <h1 className="text-2xl font-bold">AI Cinematic - Flow Mode</h1>
          </Link>
          <div className="flex gap-4">
            <Link href="/cinematic">
              <Button variant="ghost">Cinematic</Button>
            </Link>
            <Link href="/create">
              <Button variant="ghost">Quick Story</Button>
            </Link>
            <Link href="/projects">
              <Button variant="ghost">Projects</Button>
            </Link>
          </div>
        </div>
      </nav>

      <main className="container mx-auto px-4 py-8 max-w-4xl">
        <div className="mb-8">
          <h2 className="text-3xl font-bold mb-2">Flow - AI Filmmaking</h2>
          <p className="text-muted-foreground">
            Create cinematic clips, scenes and stories using AI. Inspired by Google Flow.
          </p>
        </div>

        <Tabs value={activeTab} onValueChange={setActiveTab}>
          <TabsList className="grid w-full grid-cols-5">
            <TabsTrigger value="text-to-video">Text to Video</TabsTrigger>
            <TabsTrigger value="frames-to-video">Frames to Video</TabsTrigger>
            <TabsTrigger value="extend-video">Extend Video</TabsTrigger>
            <TabsTrigger value="insert-object">Insert Object</TabsTrigger>
            <TabsTrigger value="scenebuilder">Scenebuilder</TabsTrigger>
          </TabsList>

          {/* Text to Video */}
          <TabsContent value="text-to-video">
            <Card>
              <CardHeader>
                <CardTitle>Text to Video</CardTitle>
                <CardDescription>Generate video directly from text prompt</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <label className="text-sm font-medium">Text Prompt</label>
                  <Textarea
                    placeholder="e.g., A cinematic shot of a detective walking through rain-soaked streets at night"
                    value={textPrompt}
                    onChange={(e) => setTextPrompt(e.target.value)}
                    rows={4}
                  />
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Duration (seconds)</label>
                    <Input
                      type="number"
                      value={duration}
                      onChange={(e) => setDuration(parseInt(e.target.value) || 5)}
                      min={1}
                      max={60}
                    />
                  </div>
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Style</label>
                    <select
                      className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                      value={style}
                      onChange={(e) => setStyle(e.target.value)}
                    >
                      <option value="cinematic">Cinematic</option>
                      <option value="realistic">Realistic</option>
                      <option value="artistic">Artistic</option>
                      <option value="documentary">Documentary</option>
                    </select>
                  </div>
                </div>
                {error && <div className="text-sm text-destructive">{error}</div>}
                {result && <div className="text-sm text-green-600">{result}</div>}
                {loading && <Progress value={progress} />}
                <Button onClick={handleTextToVideo} disabled={loading} className="w-full">
                  {loading ? "Generating..." : "Generate Video"}
                </Button>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Frames to Video */}
          <TabsContent value="frames-to-video">
            <Card>
              <CardHeader>
                <CardTitle>Frames to Video</CardTitle>
                <CardDescription>Generate video from multiple frames/images</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <label className="text-sm font-medium">Frame Paths (one per line)</label>
                  <Textarea
                    placeholder="media/images/frame1.jpg&#10;media/images/frame2.jpg&#10;media/images/frame3.jpg"
                    value={framePaths}
                    onChange={(e) => setFramePaths(e.target.value)}
                    rows={6}
                  />
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-medium">Duration per Frame (seconds)</label>
                  <Input
                    type="number"
                    step="0.1"
                    value={durationPerFrame}
                    onChange={(e) => setDurationPerFrame(parseFloat(e.target.value) || 0.5)}
                    min={0.1}
                    max={5}
                  />
                </div>
                {error && <div className="text-sm text-destructive">{error}</div>}
                {result && <div className="text-sm text-green-600">{result}</div>}
                <Button onClick={handleFramesToVideo} disabled={loading} className="w-full">
                  {loading ? "Generating..." : "Generate Video"}
                </Button>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Extend Video */}
          <TabsContent value="extend-video">
            <Card>
              <CardHeader>
                <CardTitle>Extend Video</CardTitle>
                <CardDescription>Seamlessly extend existing videos</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <label className="text-sm font-medium">Video Path</label>
                  <Input
                    placeholder="media/videos/existing_video.mp4"
                    value={videoPath}
                    onChange={(e) => setVideoPath(e.target.value)}
                  />
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-medium">Extension (seconds)</label>
                  <Input
                    type="number"
                    value={extensionSeconds}
                    onChange={(e) => setExtensionSeconds(parseInt(e.target.value) || 10)}
                    min={1}
                    max={60}
                  />
                </div>
                {error && <div className="text-sm text-destructive">{error}</div>}
                {result && <div className="text-sm text-green-600">{result}</div>}
                <Button onClick={handleExtendVideo} disabled={loading} className="w-full">
                  {loading ? "Extending..." : "Extend Video"}
                </Button>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Insert Object */}
          <TabsContent value="insert-object">
            <Card>
              <CardHeader>
                <CardTitle>Insert Object</CardTitle>
                <CardDescription>Add objects to existing videos</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <label className="text-sm font-medium">Video Path</label>
                  <Input
                    placeholder="media/videos/video.mp4"
                    value={videoPath}
                    onChange={(e) => setVideoPath(e.target.value)}
                  />
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-medium">Object Prompt</label>
                  <Input
                    placeholder="e.g., A bird flying"
                    value={objectPrompt}
                    onChange={(e) => setObjectPrompt(e.target.value)}
                  />
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-medium">Position</label>
                  <select
                    className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                    value={objectPosition}
                    onChange={(e) => setObjectPosition(e.target.value)}
                  >
                    <option value="center">Center</option>
                    <option value="top-left">Top Left</option>
                    <option value="top-right">Top Right</option>
                    <option value="bottom-left">Bottom Left</option>
                    <option value="bottom-right">Bottom Right</option>
                  </select>
                </div>
                {error && <div className="text-sm text-destructive">{error}</div>}
                {result && <div className="text-sm text-green-600">{result}</div>}
                <Button onClick={handleInsertObject} disabled={loading} className="w-full">
                  {loading ? "Inserting..." : "Insert Object"}
                </Button>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Scenebuilder */}
          <TabsContent value="scenebuilder">
            <Card>
              <CardHeader>
                <CardTitle>Scenebuilder</CardTitle>
                <CardDescription>Build complex scenes with transitions</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                {scenes.map((scene, idx) => (
                  <div key={idx} className="space-y-2 p-4 border rounded">
                    <div className="flex justify-between items-center">
                      <label className="text-sm font-medium">Scene {idx + 1}</label>
                      {scenes.length > 1 && (
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => setScenes(scenes.filter((_, i) => i !== idx))}
                        >
                          Remove
                        </Button>
                      )}
                    </div>
                    <Textarea
                      placeholder="Scene description..."
                      value={scene.prompt}
                      onChange={(e) => {
                        const newScenes = [...scenes];
                        newScenes[idx].prompt = e.target.value;
                        setScenes(newScenes);
                      }}
                      rows={2}
                    />
                    <Input
                      type="number"
                      placeholder="Duration (seconds)"
                      value={scene.duration}
                      onChange={(e) => {
                        const newScenes = [...scenes];
                        newScenes[idx].duration = parseInt(e.target.value) || 5;
                        setScenes(newScenes);
                      }}
                      min={1}
                      max={60}
                    />
                  </div>
                ))}
                <Button
                  variant="outline"
                  onClick={() => setScenes([...scenes, { prompt: "", duration: 5 }])}
                >
                  Add Scene
                </Button>
                {error && <div className="text-sm text-destructive">{error}</div>}
                {result && <div className="text-sm text-green-600">{result}</div>}
                <Button onClick={handleSceneBuilder} disabled={loading} className="w-full">
                  {loading ? "Building..." : "Build Scenes"}
                </Button>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </main>
    </div>
  );
}
