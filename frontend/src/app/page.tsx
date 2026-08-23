"use client";

import React, { useState } from "react";
import { Upload, CheckCircle, AlertCircle, FileText } from "lucide-react";
import axios from "axios";

export default function Home() {
  const [file, setFile] = useState<File | null>(null);
  const [jobDesc, setJobDesc] = useState("We are looking for a Senior Full-Stack Engineer with strong Python and React experience. Cloud experience (AWS/Kubernetes) is a plus.");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);

  const handleUpload = async () => {
    if (!file) return;
    setLoading(true);

    try {
      // Create job first
      const jobRes = await axios.post("http://localhost:8000/jobs", {
        title: "Senior Full-Stack Engineer",
        description: jobDesc,
      });

      // Upload resume
      const formData = new FormData();
      formData.append("job_id", jobRes.data.id);
      formData.append("file", file);

      const resRes = await axios.post("http://localhost:8000/resumes/upload", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });

      setResult(resRes.data);
    } catch (err) {
      console.error(err);
      alert("An error occurred. Make sure backend is running.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#f7f8fa] flex flex-col items-center justify-center p-8 font-sans">
      {!result ? (
        <div className="w-full max-w-2xl bg-white p-8 rounded-2xl shadow-sm border border-gray-100">
          <h1 className="text-2xl font-semibold text-gray-900 mb-6">Smart Resume Screener</h1>
          
          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700 mb-2">Job Description</label>
            <textarea
              className="w-full p-4 border border-gray-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 transition-all text-gray-700"
              rows={4}
              value={jobDesc}
              onChange={(e) => setJobDesc(e.target.value)}
            />
          </div>

          <div className="mb-8">
            <label className="block text-sm font-medium text-gray-700 mb-2">Upload Resume (PDF)</label>
            <div className="border-2 border-dashed border-gray-200 rounded-xl p-8 text-center hover:bg-gray-50 transition-colors cursor-pointer relative">
              <input
                type="file"
                className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                accept=".pdf"
                onChange={(e) => setFile(e.target.files?.[0] || null)}
              />
              <div className="flex flex-col items-center justify-center space-y-3 pointer-events-none">
                <Upload className="w-8 h-8 text-gray-400" />
                <div className="text-sm text-gray-600">
                  {file ? <span className="font-semibold text-blue-600">{file.name}</span> : <span>Drag & drop or <span className="text-blue-600 font-medium">browse</span></span>}
                </div>
              </div>
            </div>
          </div>

          <button
            onClick={handleUpload}
            disabled={!file || loading}
            className="w-full bg-slate-900 hover:bg-slate-800 text-white font-medium py-4 px-6 rounded-xl transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
          >
            {loading ? (
              <div className="w-5 h-5 border-2 border-white/20 border-t-white rounded-full animate-spin" />
            ) : (
              <>
                <FileText className="w-5 h-5" />
                <span>Screen Resume</span>
              </>
            )}
          </button>
        </div>
      ) : (
        <div className="w-full max-w-5xl bg-white rounded-3xl shadow-[0_8px_30px_rgb(0,0,0,0.04)] border border-gray-100 p-10 flex flex-col md:flex-row gap-12 relative overflow-hidden">
          {/* Subtle background decoration */}
          <div className="absolute top-0 right-0 w-64 h-64 bg-gradient-to-br from-blue-50 to-teal-50 rounded-full blur-3xl opacity-50 -translate-y-1/2 translate-x-1/2" />
          
          {/* Left Column: Score & Skills */}
          <div className="flex-1 space-y-10 relative z-10">
            {/* Score Section */}
            <div>
              <div className="flex items-end space-x-3 mb-6">
                <h2 className="text-2xl font-semibold text-slate-900">AI Resume Match Score</h2>
              </div>
              <div className="flex items-center space-x-8">
                {/* Gauge Circle */}
                <div className="relative flex items-center justify-center w-40 h-40 rounded-full bg-gray-50 border-8 border-gray-100">
                  <svg className="absolute inset-0 w-full h-full -rotate-90 transform">
                    <circle cx="72" cy="72" r="64" fill="none" className="stroke-teal-500" strokeWidth="8" strokeDasharray="402" strokeDashoffset={402 - (402 * result.match_score) / 100} strokeLinecap="round" />
                  </svg>
                  <div className="flex flex-col items-center justify-center">
                    <span className="text-4xl font-bold text-slate-800">{result.match_score}%</span>
                    <CheckCircle className="w-5 h-5 text-teal-500 mt-2" />
                  </div>
                </div>
                {/* Quick Stats */}
                <div className="space-y-4">
                  <div className="flex items-center space-x-3 text-slate-700">
                    <span className="font-semibold text-lg">{result.match_score}%</span>
                    <span className="text-slate-400">|</span>
                    <span>Overall Match</span>
                  </div>
                  <div className="flex items-center space-x-3 text-slate-700">
                    <span className="font-semibold text-lg">{result.name}</span>
                    <span className="text-slate-400">|</span>
                    <span className="text-sm truncate w-32">{result.email}</span>
                  </div>
                </div>
              </div>
            </div>

            {/* Skills Section */}
            <div>
              <h3 className="text-xl font-semibold text-slate-900 mb-6">Matched Skills & Expertise</h3>
              <div className="flex flex-wrap gap-2.5">
                {result.skills && result.skills.map((skill: string, idx: number) => {
                  const colors = [
                    "bg-blue-100 text-blue-800",
                    "bg-rose-100 text-rose-800",
                    "bg-amber-100 text-amber-800",
                    "bg-teal-100 text-teal-800",
                    "bg-indigo-100 text-indigo-800",
                    "bg-emerald-100 text-emerald-800",
                  ];
                  const color = colors[idx % colors.length];
                  return (
                    <span key={idx} className={`px-4 py-1.5 rounded-full text-sm font-medium ${color}`}>
                      {skill}
                    </span>
                  );
                })}
              </div>
            </div>
          </div>

          {/* Divider */}
          <div className="hidden md:block w-px bg-gradient-to-b from-gray-100 via-gray-200 to-gray-100" />

          {/* Right Column: Evaluation */}
          <div className="flex-1 relative z-10 flex flex-col justify-center">
            <h2 className="text-2xl font-semibold text-slate-900 mb-6">AI Evaluation & Insights</h2>
            <div className="space-y-6">
              <div>
                <h4 className="text-sm font-semibold text-slate-900 uppercase tracking-wider mb-3">Evaluation Summary</h4>
                <p className="text-slate-600 leading-relaxed text-[15px]">
                  {result.justification || "No justification provided by AI."}
                </p>
              </div>
              <div className="pt-6">
                <button onClick={() => setResult(null)} className="text-sm font-medium text-blue-600 hover:text-blue-700 transition-colors">
                  ← Process another candidate
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
