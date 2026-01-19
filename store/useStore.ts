import { create } from "zustand";
import { Character, Story, Project } from "@/types";

interface AppState {
  characters: Character[];
  stories: Story[];
  projects: Project[];
  currentProject: Project | null;

  // Character actions
  addCharacter: (character: Character) => void;
  updateCharacter: (id: string, updates: Partial<Character>) => void;
  deleteCharacter: (id: string) => void;
  setCharacters: (characters: Character[]) => void;
  getCharacter: (id: string) => Character | undefined;

  // Story actions
  addStory: (story: Story) => void;
  updateStory: (id: string, updates: Partial<Story>) => void;
  deleteStory: (id: string) => void;

  // Project actions
  addProject: (project: Project) => void;
  updateProject: (id: string, updates: Partial<Project>) => void;
  setProjects: (projects: Project[]) => void;
  setCurrentProject: (project: Project | null) => void;
}

export const useStore = create<AppState>((set, get) => ({
  characters: [],
  stories: [],
  projects: [],
  currentProject: null,

  addCharacter: (character) =>
    set((state) => {
      // Check if character already exists
      const exists = state.characters.some((c) => c.id === character.id);
      if (exists) {
        // Update existing character
        return {
          characters: state.characters.map((c) => (c.id === character.id ? character : c)),
        };
      }
      // Add new character
      return {
        characters: [...state.characters, character],
      };
    }),

  setCharacters: (characters) =>
    set({
      characters,
    }),

  updateCharacter: (id, updates) =>
    set((state) => ({
      characters: state.characters.map((c) => (c.id === id ? { ...c, ...updates } : c)),
    })),

  deleteCharacter: (id) =>
    set((state) => ({
      characters: state.characters.filter((c) => c.id !== id),
    })),

  getCharacter: (id) => {
    return get().characters.find((c) => c.id === id);
  },

  addStory: (story) =>
    set((state) => ({
      stories: [...state.stories, story],
    })),

  updateStory: (id, updates) =>
    set((state) => ({
      stories: state.stories.map((s) => (s.id === id ? { ...s, ...updates } : s)),
    })),

  deleteStory: (id) =>
    set((state) => ({
      stories: state.stories.filter((s) => s.id !== id),
    })),

  addProject: (project) =>
    set((state) => {
      // Check if project already exists
      const exists = state.projects.some((p) => p.id === project.id);
      if (exists) {
        // Update existing project
        return {
          projects: state.projects.map((p) => (p.id === project.id ? project : p)),
        };
      }
      // Add new project
      return {
        projects: [...state.projects, project],
      };
    }),

  updateProject: (id, updates) =>
    set((state) => ({
      projects: state.projects.map((p) => (p.id === id ? { ...p, ...updates } : p)),
      currentProject:
        state.currentProject?.id === id
          ? { ...state.currentProject, ...updates }
          : state.currentProject,
    })),

  setProjects: (projects) =>
    set({
      projects,
    }),

  setCurrentProject: (project) =>
    set({
      currentProject: project,
    }),
}));
