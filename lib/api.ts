import axios from "axios";
import { StoryGenerationRequest, Character, Story, Project, CinematicGenerationRequest, CinematicGenerationResponse, CinematicStatus } from "@/types";

// Use direct backend URL - CORS is configured on backend
// In production, you might want to use a proxy or set this via environment variable
const API_BASE = typeof window !== "undefined" 
  ? "http://localhost:8000/api"
  : "/api/backend";

export const api = {
  // Story generation
  generateStory: async (request: StoryGenerationRequest): Promise<Story> => {
    const response = await axios.post(`${API_BASE}/story/generate`, request);
    return response.data;
  },

  // Characters
  getCharacters: async (): Promise<Character[]> => {
    const response = await axios.get(`${API_BASE}/characters`);
    return response.data;
  },

  createCharacter: async (character: Omit<Character, "id" | "createdAt">): Promise<Character> => {
    const response = await axios.post(`${API_BASE}/characters`, character);
    return response.data;
  },

  updateCharacter: async (id: string, updates: Partial<Character>): Promise<Character> => {
    const response = await axios.put(`${API_BASE}/characters/${id}`, updates);
    return response.data;
  },

  deleteCharacter: async (id: string): Promise<void> => {
    await axios.delete(`${API_BASE}/characters/${id}`);
  },

  uploadCharacterImage: async (id: string, file: File): Promise<Character> => {
    const formData = new FormData();
    formData.append("file", file);
    const response = await axios.post(`${API_BASE}/characters/${id}/image`, formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    return response.data;
  },

  // Projects
  getProjects: async (): Promise<Project[]> => {
    const response = await axios.get(`${API_BASE}/projects`);
    return response.data;
  },

  createProject: async (storyId: string): Promise<Project> => {
    const response = await axios.post(`${API_BASE}/projects`, { storyId });
    return response.data;
  },

  getProject: async (id: string): Promise<Project> => {
    const response = await axios.get(`${API_BASE}/projects/${id}`);
    return response.data;
  },

  startRender: async (projectId: string): Promise<Project> => {
    const response = await axios.post(`${API_BASE}/projects/${projectId}/render`);
    return response.data;
  },

  getRenderProgress: async (projectId: string): Promise<{ progress: number; status: string; error?: string }> => {
    const response = await axios.get(`${API_BASE}/projects/${projectId}/progress`);
    return response.data;
  },

  // Cinematic video generation
  generateCinematicVideo: async (request: CinematicGenerationRequest): Promise<CinematicGenerationResponse> => {
    const response = await axios.post(`${API_BASE}/cinematic/generate`, request);
    return response.data;
  },

  getCinematicStatus: async (projectId: string): Promise<CinematicStatus> => {
    const response = await axios.get(`${API_BASE}/cinematic/project/${projectId}/status`);
    return response.data;
  },

  getStoryScenes: async (storyId: string): Promise<{ storyId: string; totalScenes: number; scenes: StoryScene[] }> => {
    const response = await axios.get(`${API_BASE}/cinematic/scenes/${storyId}`);
    return response.data;
  },

  // Flow-style pipeline
  createFromPrompt: async (request: {
    prompt: string;
    genre?: string;
    mood?: string;
    style?: string;
    targetDurationMinutes?: number;
  }): Promise<{ projectId: string; status: string; message: string }> => {
    const response = await axios.post(`${API_BASE}/flow/create`, request);
    return response.data;
  },

  refineVideo: async (projectId: string, changes: {
    text?: string;
    mood?: string;
    genre?: string;
    style?: string;
    duration?: number;
  }): Promise<{ projectId: string; status: string; message: string }> => {
    const response = await axios.post(`${API_BASE}/flow/refine/${projectId}`, changes);
    return response.data;
  },

  getFlowProject: async (projectId: string): Promise<any> => {
    const response = await axios.get(`${API_BASE}/flow/project/${projectId}`);
    return response.data;
  },
};
