"use client";

import { useEffect, useState } from "react";
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar, Legend,
  LineChart, Line, PieChart, Pie, Cell,
} from "recharts";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { opportunitiesApi, catalogApi, type Opportunity, type MatchItem } from "@/lib/api";

const COLORS = ["#2563eb", "#16a34a", "#dc2626", "#f59e0b", "#8b5cf6", "#ec4899"];

export function OpportunitiesByMarketChart() {
  const [data, setData] = useState<{ name: string; value: number }[]>([]);

  useEffect(() => {
    opportunitiesApi.getOpportunities({ limit: "50" }).then(res => {
      const counts: Record<string, number> = {};
      res.opportunities.forEach(o => {
        const market = o.market.replace(/-/g, " ");
        counts[market] = (counts[market] || 0) + 1;
      });
      setData(Object.entries(counts).map(([name, value]) => ({ name, value })));
    });
  }, []);

  if (!data.length) return <Skeleton className="h-64" />;

  return (
    <Card>
      <CardHeader><CardTitle className="text-sm">Oportunidades por Mercado</CardTitle></CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={220}>
          <PieChart><Pie data={data} cx="50%" cy="50%" outerRadius={80} dataKey="value" label={({ name, value }) => `${name}: ${value}`}>{data.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}</Pie><Tooltip /></PieChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
}

export function EVDistributionChart() {
  const [data, setData] = useState<{ range: string; count: number }[]>([]);

  useEffect(() => {
    opportunitiesApi.getOpportunities({ limit: "50", min_ev: "-100" }).then(res => {
      const ranges = { "< -5%": 0, "-5% a 0%": 0, "0% a 5%": 0, "5% a 10%": 0, "> 10%": 0 };
      res.opportunities.forEach(o => {
        if (o.expected_value_pct < -5) ranges["< -5%"]++;
        else if (o.expected_value_pct < 0) ranges["-5% a 0%"]++;
        else if (o.expected_value_pct < 5) ranges["0% a 5%"]++;
        else if (o.expected_value_pct < 10) ranges["5% a 10%"]++;
        else ranges["> 10%"]++;
      });
      setData(Object.entries(ranges).map(([range, count]) => ({ range, count })));
    });
  }, []);

  if (!data.length) return <Skeleton className="h-64" />;

  return (
    <Card>
      <CardHeader><CardTitle className="text-sm">Distribuição de EV</CardTitle></CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={220}>
          <BarChart data={data}><CartesianGrid strokeDasharray="3 3" /><XAxis dataKey="range" tick={{ fontSize: 11 }} /><YAxis /><Tooltip /><Bar dataKey="count" fill="#2563eb" radius={[4, 4, 0, 0]} /></BarChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
}

export function ScoreConfidenceChart() {
  const [data, setData] = useState<{ score: number; confidence: number; match: string }[]>([]);

  useEffect(() => {
    opportunitiesApi.getOpportunities({ limit: "10" }).then(res => {
      setData(res.opportunities.map(o => ({
        score: o.betvision_score,
        confidence: o.confidence * 100,
        match: `${o.home_team} vs ${o.away_team}`.substring(0, 20),
      })));
    });
  }, []);

  if (!data.length) return <Skeleton className="h-64" />;

  return (
    <Card>
      <CardHeader><CardTitle className="text-sm">Score vs Confiança</CardTitle></CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={220}>
          <BarChart data={data} layout="vertical"><CartesianGrid strokeDasharray="3 3" /><XAxis type="number" domain={[0, 100]} /><YAxis dataKey="match" type="category" tick={{ fontSize: 10 }} width={120} /><Tooltip /><Legend /><Bar dataKey="score" fill="#2563eb" name="Score" radius={[0, 4, 4, 0]} /><Bar dataKey="confidence" fill="#16a34a" name="Confiança %" radius={[0, 4, 4, 0]} /></BarChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
}

export function TeamRadarComparison({ homeTeam, awayTeam }: { homeTeam: string; awayTeam: string }) {
  const stats = [
    { subject: "Ataque", home: 75, away: 60, fullMark: 100 },
    { subject: "Defesa", home: 65, away: 80, fullMark: 100 },
    { subject: "Posse", home: 55, away: 58, fullMark: 100 },
    { subject: "Forma", home: 70, away: 45, fullMark: 100 },
    { subject: "Casa/Fora", home: 80, away: 35, fullMark: 100 },
    { subject: "xG", home: 72, away: 55, fullMark: 100 },
  ];

  return (
    <Card>
      <CardHeader><CardTitle className="text-sm">Comparativo: {homeTeam} vs {awayTeam}</CardTitle></CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={280}>
          <RadarChart data={stats}><PolarGrid /><PolarAngleAxis dataKey="subject" tick={{ fontSize: 11 }} /><PolarRadiusAxis angle={30} domain={[0, 100]} /><Radar name={homeTeam} dataKey="home" stroke="#2563eb" fill="#2563eb" fillOpacity={0.3} /><Radar name={awayTeam} dataKey="away" stroke="#dc2626" fill="#dc2626" fillOpacity={0.3} /><Legend /></RadarChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
}

export function BankrollEvolutionChart() {
  // Simulated data for MVP
  const data = Array.from({ length: 30 }, (_, i) => ({
    day: i + 1,
    balance: 1000 + Math.sin(i * 0.3) * 150 + i * 5 + Math.random() * 50,
  }));

  return (
    <Card>
      <CardHeader><CardTitle className="text-sm">Evolução da Banca (30 dias)</CardTitle></CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={220}>
          <LineChart data={data}><CartesianGrid strokeDasharray="3 3" /><XAxis dataKey="day" tick={{ fontSize: 11 }} /><YAxis domain={["auto", "auto"]} /><Tooltip /><Line type="monotone" dataKey="balance" stroke="#2563eb" strokeWidth={2} dot={false} /></LineChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
}
