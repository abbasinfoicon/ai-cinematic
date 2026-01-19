"use client";

import { useState, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Card } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { api } from "@/lib/api";
import ReactPlayer from "react-player";
import { Play, RefreshCw, Download, Edit2, Check } from "lucide-react";
import axios from "axios";

const API_BASE = typeof window !== "undefined" 
  ? "http://localhost:8000/api"
  : "/api/backend";

export default function FlowPreviewPage() {
  const params = useParams();
  const router = useRouter();
  const projectId = params.id as string;
  
  const [project, setProject] = useState<any>(null);
  const [status, setStatus] = useState("generating");
  const [progress, setProgress] = useState(0);
  const [isRefining, setIsRefining] = useState(false);
  const [isEditing, setIsEditing] = useState(false);
  const [editedText, setEditedText] = useState("");

  useEffect(() => {
    if (projectId) {
      loadProject();
      startPolling();
    }
  }, [projectId]);

  const loadProject = async () => {
    try {
      const response = await axios.get(`${API_BASE}/flow/project/${projectId}`);
      setProject(response.data);
      setStatus(response.data.status);
      setProgress(response.data.progress || 0);
      
      if (response.data.videoUrl) {
        setStatus("completed");
      }
      
      // Load initial text for editing
      if (response.data.story && !editedText) {
        setEditedText(response.data.story.topic || "");
      }
    } catch (err) {
      console.error("Failed to load project:", err);
    }
  };

  const startPolling = () => {
    const interval = setInterval(async () => {
      if (status === "completed" || status === "failed") {
        clearInterval(interval);
        return;
      }
      await loadProject();
    }, 2000);

    return () => clearInterval(interval);
  };

  const handleRefine = async () => {
    if (!editedText.trim()) return;

    setIsRefining(true);
    try {
      await api.refineVideo(projectId, {
        text: editedText,
      });
      setStatus("refining");
      setIsEditing(false);
      startPolling();
    } catch (err: any) {
      console.error("Refine failed:", err);
      alert(err.response?.data?.detail || "Failed to refine video");
    } finally {
      setIsRefining(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-800">
      <div className="container mx-auto px-4 py-8 max-w-6xl">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-light text-gray-900 dark:text-gray-100 mb-2">
            {project?.interpreted?.title || "Your Video"}
          </h1>
          <p className="text-gray-500 dark:text-gray-400">
            {project?.interpreted?.sceneCount || 0} scenes • {project?.interpreted?.mood || "neutral"} mood
          </p>
        </div>

        {/* Video Preview Area */}
        <Card className="mb-6 p-0 border-0 shadow-xl overflow-hidden">
          {status === "completed" && project?.videoUrl ? (
            <div className="aspect-video bg-black">
              <ReactPlayer
                url={project.videoUrl}
                controls
                width="100%"
                height="100%"
                playing={false}
              />
            </div>
          ) : (
            <div className="aspect-video bg-gray-900 flex items-center justify-center">
              <div className="text-center">
                {status === "generating" || status === "refining" ? (
                  <>
                    <RefreshCw className="h-12 w-12 text-gray-400 animate-spin mx-auto mb-4" />
                    <p className="text-gray-400 mb-2">Creating your video...</p>
                    <Progress value={progress} className="w-64 mx-auto" />
                    <p className="text-gray-500 text-sm mt-2">{progress}%</p>
                  </>
                ) : (
                  <p className="text-gray-400">Video will appear here when ready</p>
                )}
              </div>
            </div>
          )}
        </Card>

        {/* Refine Section (Flow-like) */}
        {status === "completed" && (
          <Card className="p-6 border-0 shadow-lg">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-xl font-light">Refine</h2>
              <Button
                variant="ghost"
                onClick={() => setIsEditing(!isEditing)}
                size="sm"
              >
                {isEditing ? (
                  <>
                    <Check className="h-4 w-4 mr-2" />
                    Done
                  </>
                ) : (
                  <>
                    <Edit2 className="h-4 w-4 mr-2" />
                    Edit Text
                  </>
                )}
              </Button>
            </div>

            {isEditing ? (
              <div className="space-y-4">
                <Textarea
                  placeholder="Edit your story text..."
                  value={editedText}
                  onChange={(e) => setEditedText(e.target.value)}
                  className="min-h-[150px]"
                />
                <div className="flex gap-2">
                  <Button
                    onClick={handleRefine}
                    disabled={isRefining || !editedText.trim()}
                    className="bg-gray-900 hover:bg-gray-800"
                  >
                    {isRefining ? "Refining..." : "Apply Changes"}
                  </Button>
                  <Button
                    variant="outline"
                    onClick={() => setIsEditing(false)}
                  >
                    Cancel
                  </Button>
                </div>
              </div>
            ) : (
              <p className="text-gray-500 text-sm">
                Click "Edit Text" to refine your video. Changes will regenerate the video while keeping character consistency.
              </p>
            )}
          </Card>
        )}

        {/* Actions */}
        {status === "completed" && project?.videoUrl && (
          <div className="flex gap-4 justify-center mt-6">
            <Button
              asChild
              className="bg-gray-900 hover:bg-gray-800"
            >
              <a href={project.videoUrl} download>
                <Download className="h-4 w-4 mr-2" />
                Download
              </a>
            </Button>
            <Button
              variant="outline"
              onClick={() => router.push("/")}
            >
              Create Another
            </Button>
          </div>
        )}
      </div>
    </div>
  );
}
