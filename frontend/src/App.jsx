import React, { useEffect, useState } from "react";
import Navbar from "./components/Navbar";
import HeroSection from "./components/HeroSection";
import AboutCBRSection from "./components/AboutCBRSection";
import FrameworkWorkflowSection from "./components/FrameworkWorkflowSection";
import PredictionToolSection, {
  INITIAL_SOIL_FORM,
  buildApiPayload,
} from "./components/PredictionToolSection";
import UncertaintyAndSRISection from "./components/UncertaintyAndSRISection";
import MinimumTestSection from "./components/MinimumTestSection";
import ModelPerformanceSection from "./components/ModelPerformanceSection";
import DatasetSection from "./components/DatasetSection";
import AboutProjectSection from "./components/AboutProjectSection";
import { api } from "./api/client";

export default function App() {
  const [datasetSummary, setDatasetSummary] = useState(null);
  const [modelPerformance, setModelPerformance] = useState(null);
  const [form, setForm] = useState(INITIAL_SOIL_FORM);
  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const runPrediction = async (currentForm) => {
    setLoading(true);
    setError("");
    try {
      const payload = buildApiPayload(currentForm);
      const res = await api.predict(payload);
      setPrediction(res);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    api.datasetSummary().then(setDatasetSummary).catch(() => {});
    api.modelPerformance().then(setModelPerformance).catch(() => {});
    runPrediction(INITIAL_SOIL_FORM);
  }, []);

  return (
    <div className="min-h-screen flex flex-col bg-slate-50 text-slate-800">
      <Navbar />
      <main className="flex-1">
        <HeroSection datasetSummary={datasetSummary} />
        <AboutCBRSection />
        <FrameworkWorkflowSection />
        <PredictionToolSection
          form={form}
          setForm={setForm}
          prediction={prediction}
          loading={loading}
          error={error}
          onPredict={runPrediction}
        />
        <UncertaintyAndSRISection prediction={prediction} />
        <MinimumTestSection form={form} />
        <ModelPerformanceSection performance={modelPerformance} />
        <DatasetSection summary={datasetSummary} />
        <AboutProjectSection />
      </main>
    </div>
  );
}
