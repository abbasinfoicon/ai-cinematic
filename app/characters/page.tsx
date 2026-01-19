"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription } from "@/components/ui/dialog";
import { api } from "@/lib/api";
import { useStore } from "@/store/useStore";
import { Character } from "@/types";
import { Trash2, Lock, Unlock } from "lucide-react";

export default function CharactersPage() {
  const { characters, setCharacters, addCharacter, updateCharacter, deleteCharacter } = useStore();
  const [open, setOpen] = useState(false);
  const [editingCharacter, setEditingCharacter] = useState<Character | null>(null);
  const [formData, setFormData] = useState({
    name: "",
    gender: "male" as "male" | "female" | "other",
    ageGroup: "adult" as "child" | "teen" | "adult" | "elder",
    role: "",
    voiceType: "",
  });
  const [loading, setLoading] = useState(false);
  const [imageFile, setImageFile] = useState<File | null>(null);

  useEffect(() => {
    loadCharacters();
  }, []);

  const loadCharacters = async () => {
    try {
      const chars = await api.getCharacters();
      // Ensure all image URLs are full URLs
      const charsWithFullUrls = chars.map((char) => ({
        ...char,
        referenceImageUrl: char.referenceImageUrl?.startsWith("http")
          ? char.referenceImageUrl
          : char.referenceImageUrl?.startsWith("/")
          ? `http://localhost:8000${char.referenceImageUrl}`
          : char.referenceImageUrl
            ? `http://localhost:8000/media/characters/${char.id}.jpg`
            : undefined,
      }));
      // Replace all characters instead of adding to avoid duplicates
      setCharacters(charsWithFullUrls);
    } catch (err) {
      console.error("Failed to load characters", err);
    }
  };

  const handleOpenDialog = (character?: Character) => {
    if (character) {
      setEditingCharacter(character);
      setFormData({
        name: character.name,
        gender: character.gender,
        ageGroup: character.ageGroup,
        role: character.role,
        voiceType: character.voiceType,
      });
    } else {
      setEditingCharacter(null);
      setFormData({
        name: "",
        gender: "male",
        ageGroup: "adult",
        role: "",
        voiceType: "",
      });
    }
    setImageFile(null);
    setOpen(true);
  };

  const handleSave = async () => {
    setLoading(true);
    try {
      if (editingCharacter) {
        const updated = await api.updateCharacter(editingCharacter.id, formData);
        updateCharacter(editingCharacter.id, updated);
        if (imageFile) {
          await api.uploadCharacterImage(editingCharacter.id, imageFile);
        }
      } else {
        const newChar = await api.createCharacter({
          ...formData,
          locked: false,
        });
        addCharacter(newChar);
        if (imageFile) {
          await api.uploadCharacterImage(newChar.id, imageFile);
        }
      }
      setOpen(false);
    } catch (err) {
      console.error("Failed to save character", err);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id: string) => {
    if (confirm("Are you sure you want to delete this character?")) {
      try {
        await api.deleteCharacter(id);
        deleteCharacter(id);
      } catch (err) {
        console.error("Failed to delete character", err);
      }
    }
  };

  const handleToggleLock = async (character: Character) => {
    try {
      const updated = await api.updateCharacter(character.id, { locked: !character.locked });
      updateCharacter(character.id, updated);
    } catch (err) {
      console.error("Failed to toggle lock", err);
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
            <Link href="/projects">
              <Button variant="ghost">My Projects</Button>
            </Link>
          </div>
        </div>
      </nav>

      <main className="container mx-auto px-4 py-16">
        <div className="flex justify-between items-center mb-8">
          <div>
            <h2 className="text-3xl font-bold mb-2">Character Manager</h2>
            <p className="text-muted-foreground">Create and manage characters for your stories</p>
          </div>
          <Button onClick={() => handleOpenDialog()}>Create Character</Button>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {characters
            .filter((character, index, self) => self.findIndex((c) => c.id === character.id) === index)
            .map((character) => (
              <Card key={character.id}>
              <CardHeader>
                <div className="flex items-start justify-between">
                  <div>
                    <CardTitle>{character.name}</CardTitle>
                    <CardDescription>{character.role}</CardDescription>
                  </div>
                  <div className="flex gap-2">
                    <Button
                      variant="ghost"
                      size="icon"
                      onClick={() => handleToggleLock(character)}
                    >
                      {character.locked ? (
                        <Lock className="h-4 w-4" />
                      ) : (
                        <Unlock className="h-4 w-4" />
                      )}
                    </Button>
                    <Button
                      variant="ghost"
                      size="icon"
                      onClick={() => handleDelete(character.id)}
                    >
                      <Trash2 className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                {character.referenceImageUrl && (
                  <img
                    src={
                      character.referenceImageUrl.startsWith("http")
                        ? character.referenceImageUrl
                        : character.referenceImageUrl.startsWith("/")
                        ? `http://localhost:8000${character.referenceImageUrl}`
                        : `http://localhost:8000/media/characters/${character.id}.jpg`
                    }
                    alt={character.name}
                    className="w-full h-48 object-cover rounded mb-4"
                    onError={(e) => {
                      console.error("Image load error - Original URL:", character.referenceImageUrl);
                      console.error("Image load error - Resolved URL:", e.currentTarget.src);
                    }}
                  />
                )}
                <div className="space-y-2 text-sm">
                  <div>
                    <span className="font-medium">Gender:</span> {character.gender}
                  </div>
                  <div>
                    <span className="font-medium">Age:</span> {character.ageGroup}
                  </div>
                  <div>
                    <span className="font-medium">Voice:</span> {character.voiceType}
                  </div>
                  <div className="pt-2">
                    <Button
                      variant="outline"
                      size="sm"
                      className="w-full"
                      onClick={() => handleOpenDialog(character)}
                    >
                      Edit
                    </Button>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>

        {characters.length === 0 && (
          <div className="text-center py-16">
            <p className="text-muted-foreground mb-4">No characters yet</p>
            <Button onClick={() => handleOpenDialog()}>Create Your First Character</Button>
          </div>
        )}

        <Dialog open={open} onOpenChange={setOpen}>
          <DialogContent className="max-w-2xl">
            <DialogHeader>
              <DialogTitle>{editingCharacter ? "Edit Character" : "Create Character"}</DialogTitle>
              <DialogDescription>
                {editingCharacter
                  ? "Update character details and reference image"
                  : "Create a new character with a reference image for consistency"}
              </DialogDescription>
            </DialogHeader>
            <div className="space-y-4">
              <div className="space-y-2">
                <label className="text-sm font-medium">Name</label>
                <Input
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  placeholder="Character name"
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <label className="text-sm font-medium">Gender</label>
                  <Select
                    value={formData.gender}
                    onChange={(e) =>
                      setFormData({ ...formData, gender: e.target.value as any })
                    }
                  >
                    <option value="male">Male</option>
                    <option value="female">Female</option>
                    <option value="other">Other</option>
                  </Select>
                </div>

                <div className="space-y-2">
                  <label className="text-sm font-medium">Age Group</label>
                  <Select
                    value={formData.ageGroup}
                    onChange={(e) =>
                      setFormData({ ...formData, ageGroup: e.target.value as any })
                    }
                  >
                    <option value="child">Child</option>
                    <option value="teen">Teen</option>
                    <option value="adult">Adult</option>
                    <option value="elder">Elder</option>
                  </Select>
                </div>
              </div>

              <div className="space-y-2">
                <label className="text-sm font-medium">Role</label>
                <Input
                  value={formData.role}
                  onChange={(e) => setFormData({ ...formData, role: e.target.value })}
                  placeholder="e.g., Detective, Hero, Villain"
                />
              </div>

              <div className="space-y-2">
                <label className="text-sm font-medium">Voice Type</label>
                <Input
                  value={formData.voiceType}
                  onChange={(e) => setFormData({ ...formData, voiceType: e.target.value })}
                  placeholder="e.g., deep_male, soft_female"
                />
              </div>

              <div className="space-y-2">
                <label className="text-sm font-medium">Reference Image</label>
                <Input
                  type="file"
                  accept="image/*"
                  onChange={(e) => setImageFile(e.target.files?.[0] || null)}
                />
                <p className="text-xs text-muted-foreground">
                  Upload a master reference image. This will be used for all scenes to maintain
                  consistency.
                </p>
              </div>

              <div className="flex justify-end gap-2">
                <Button variant="outline" onClick={() => setOpen(false)}>
                  Cancel
                </Button>
                <Button onClick={handleSave} disabled={loading}>
                  {loading ? "Saving..." : "Save"}
                </Button>
              </div>
            </div>
          </DialogContent>
        </Dialog>
      </main>
    </div>
  );
}
