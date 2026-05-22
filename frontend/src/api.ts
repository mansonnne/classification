import axios from "axios";
import type {
  ClassFeatureDescriptionUpdateInput,
  ClassFeatureValueUpdateInput,
  ClassificationResult,
  Feature,
  FeatureCreateInput,
  InstanceValueInput,
  KnowledgeBase,
  KnowledgeIntegrity,
  PossibleValue,
  PossibleValueCreateInput,
  ProbabilityClass,
  ProbabilityClassCreateInput
} from "./types";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL ?? "http://localhost:8000"
});

export async function getKnowledgeBase(): Promise<KnowledgeBase> {
  const response = await api.get<KnowledgeBase>("/api/knowledge-base");
  return response.data;
}

export async function checkKnowledgeIntegrity(): Promise<KnowledgeIntegrity> {
  const response = await api.get<KnowledgeIntegrity>("/api/knowledge-base/integrity");
  return response.data;
}

export async function classifyInstance(input: InstanceValueInput): Promise<ClassificationResult> {
  const response = await api.post<ClassificationResult>("/api/classification", input);
  return response.data;
}

export async function createProbabilityClass(input: ProbabilityClassCreateInput): Promise<ProbabilityClass> {
  const response = await api.post<ProbabilityClass>("/api/knowledge-base/classes", input);
  return response.data;
}

export async function deleteProbabilityClass(id: number): Promise<void> {
  await api.delete(`/api/knowledge-base/classes/${id}`);
}

export async function createFeature(input: FeatureCreateInput): Promise<Feature> {
  const response = await api.post<Feature>("/api/knowledge-base/features", input);
  return response.data;
}

export async function deleteFeature(id: number): Promise<void> {
  await api.delete(`/api/knowledge-base/features/${id}`);
}

export async function createPossibleValue(input: PossibleValueCreateInput): Promise<PossibleValue> {
  const response = await api.post<PossibleValue>("/api/knowledge-base/possible-values", input);
  return response.data;
}

export async function deletePossibleValue(id: number): Promise<void> {
  await api.delete(`/api/knowledge-base/possible-values/${id}`);
}

export async function setClassFeatureDescription(input: ClassFeatureDescriptionUpdateInput): Promise<void> {
  await api.put("/api/knowledge-base/class-feature-description", input);
}

export async function setClassFeatureValues(input: ClassFeatureValueUpdateInput): Promise<void> {
  await api.put("/api/knowledge-base/class-feature-values", input);
}
