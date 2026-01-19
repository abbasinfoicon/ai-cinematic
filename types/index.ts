export interface Character {
  id: string;
  name: string;
  gender: "male" | "female" | "other";
  ageGroup: "child" | "teen" | "adult" | "elder";
  role: string;
  voiceType: string;
  referenceImageUrl?: string;
  locked: boolean;
  createdAt: string;
}

export interface StoryScene {
  id: string;
  sceneNumber: number;
  description: string;
  dialogue: {
    characterId: string;
    characterName: string;
    text: string;
    emotion?: string;
  }[];
  visualDescription: string;
  cameraMovement?: "zoom" | "pan" | "static" | "fade";
  // Cinematic scene fields
  title?: string;
  cinematicPrompt?: string;
  cameraAngle?: "wide" | "medium" | "close-up" | "extreme-close-up" | "dutch-angle" | "aerial";
  lighting?: "natural" | "golden-hour" | "dramatic" | "low-key" | "high-key";
  mood?: string;
  duration?: number;
  narration?: string;
}

export interface Story {
  id: string;
  title: string;
  topic: string;
  genre: string;
  scenes: StoryScene[];
  characters: string[]; // Character IDs
  createdAt: string;
  updatedAt: string;
}

export interface Project {
  id: string;
  storyId: string;
  story: Story;
  status: "draft" | "generating" | "rendering" | "completed" | "failed";
  videoUrl?: string;
  renderProgress?: number;
  createdAt: string;
  updatedAt: string;
}

export interface StoryGenerationRequest {
  topic: string;
  genre: string;
  length: "short" | "long";
}

export interface StoryGenerationResponse {
  story: Story;
}

export interface CinematicGenerationRequest {
  topic: string;
  genre: string;
  targetDurationMinutes: number; // 10-40 minutes
  additionalContext?: string;
}

export interface CinematicGenerationResponse {
  projectId: string;
  jobId: string;
  status: string;
  message: string;
}

export interface CinematicStatus {
  projectId: string;
  status: string;
  progress: number;
  statusMessage: string;
  videoUrl?: string;
  error?: string;
  updatedAt: string;
}
