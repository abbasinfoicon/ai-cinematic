"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { api } from "@/lib/api";
import { useStore } from "@/store/useStore";
import { Project } from "@/types";
import { Play, Download, Trash2 } from "lucide-react";

export default function ProjectsPage() {
  const { projects, setProjects, updateProject, deleteStory } = useStore();
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadProjects();
  }, []);

  const loadProjects = async () => {
    try {
      const projs = await api.getProjects();
      // Replace all projects instead of adding to avoid duplicates
      setProjects(projs);
    } catch (err) {
      console.error("Failed to load projects", err);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (projectId: string) => {
    if (confirm("Are you sure you want to delete this project?")) {
      deleteStory(projectId);
    }
  };

  const getStatusColor = (status: Project["status"]) => {
    switch (status) {
      case "completed":
        return "text-green-600";
      case "rendering":
        return "text-blue-600";
      case "generating":
        return "text-yellow-600";
      case "failed":
        return "text-red-600";
      default:
        return "text-gray-600";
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
              <Button variant="ghost">Create Story</Button>
            </Link>
            <Link href="/characters">
              <Button variant="ghost">Characters</Button>
            </Link>
          </div>
        </div>
      </nav>

      <main className="container mx-auto px-4 py-16">
        <div className="mb-8">
          <h2 className="text-3xl font-bold mb-2">My Projects</h2>
          <p className="text-muted-foreground">View and manage your cinematic video projects</p>
        </div>

        {loading ? (
          <div className="text-center py-16">
            <p className="text-muted-foreground">Loading projects...</p>
          </div>
        ) : projects.length === 0 ? (
          <div className="text-center py-16">
            <p className="text-muted-foreground mb-4">No projects yet</p>
            <Link href="/create">
              <Button>Create Your First Story</Button>
            </Link>
          </div>
        ) : (
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {projects
              .filter((project, index, self) => self.findIndex((p) => p.id === project.id) === index)
              .map((project) => (
                <Card key={project.id}>
                <CardHeader>
                  <div className="flex items-start justify-between">
                    <div>
                      <CardTitle>{project.story.title}</CardTitle>
                      <CardDescription>{project.story.genre}</CardDescription>
                    </div>
                    <Button
                      variant="ghost"
                      size="icon"
                      onClick={() => handleDelete(project.id)}
                    >
                      <Trash2 className="h-4 w-4" />
                    </Button>
                  </div>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div>
                      <span className="text-sm font-medium">Status: </span>
                      <span className={`text-sm ${getStatusColor(project.status)}`}>
                        {project.status}
                      </span>
                    </div>

                    {project.renderProgress !== undefined && (
                      <div>
                        <div className="text-sm mb-1">Progress: {project.renderProgress}%</div>
                        <div className="w-full bg-secondary rounded-full h-2">
                          <div
                            className="bg-primary h-2 rounded-full transition-all"
                            style={{ width: `${project.renderProgress}%` }}
                          />
                        </div>
                      </div>
                    )}

                    <div className="flex gap-2">
                      <Link href={`/preview/${project.id}`} className="flex-1">
                        <Button variant="outline" className="w-full">
                          <Play className="h-4 w-4 mr-2" />
                          View
                        </Button>
                      </Link>
                      {project.videoUrl && (
                        <Button variant="outline" asChild>
                          <a href={project.videoUrl} download>
                            <Download className="h-4 w-4" />
                          </a>
                        </Button>
                      )}
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
