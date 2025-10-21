import "dotenv/config";
import express from "express";
import cors from "cors";
import helmet from "helmet";
import { PrismaClient } from "@prisma/client";
import { z } from "zod";

const app = express();
const prisma = new PrismaClient();

app.use(helmet());
app.use(cors());
app.use(express.json());

// Simple health check
app.get("/health", (_req, res) => {
  res.json({ ok: true, service: "healthsense-api" });
});

// Very basic demo auth (email only) — replace with real auth later
const LoginSchema = z.object({
  email: z.string().email(),
  password: z.string().min(1) // not used for real verification in this stub
});

app.post("/auth/login", async (req, res) => {
  const parsed = LoginSchema.safeParse(req.body);
  if (!parsed.success) {
    return res.status(400).json({ error: parsed.error.flatten() });
  }
  const { email } = parsed.data;

  // Upsert a demo user for simplicity
  const user = await prisma.user.upsert({
    where: { email },
    update: { lastLoginAt: new Date() },
    create: { email, name: email.split("@")[0] }
  });

  // Return a fake token for now
  res.json({
    token: "demo-token",
    user: { id: user.id, email: user.email, name: user.name }
  });
});

// Patients list
app.get("/patients", async (_req, res) => {
  const patients = await prisma.patient.findMany({
    orderBy: { lastName: "asc" }
  });
  res.json(patients);
});

// Patient detail
app.get("/patients/:id", async (req, res) => {
  const id = Number(req.params.id);
  if (Number.isNaN(id)) return res.status(400).json({ error: "Invalid id" });

  const patient = await prisma.patient.findUnique({
    where: { id },
    include: { risks: true, careGaps: true }
  });

  if (!patient) return res.status(404).json({ error: "Not found" });
  res.json(patient);
});

// Create patient (simple)
const PatientCreateSchema = z.object({
  firstName: z.string(),
  lastName: z.string(),
  dob: z.string().optional()
});
app.post("/patients", async (req, res) => {
  const parsed = PatientCreateSchema.safeParse(req.body);
  if (!parsed.success) {
    return res.status(400).json({ error: parsed.error.flatten() });
  }
  const p = await prisma.patient.create({ data: parsed.data });
  res.status(201).json(p);
});
app.get("/", (_req, res) => {
  res.status(200).json({
    ok: true,
    service: "healthsense-api",
    docs: ["/health", "POST /auth/login", "/patients"],
  });
});

const PORT = Number(process.env.PORT || 3001);
app.listen(PORT, () => {
  // eslint-disable-next-line no-console
  console.log(`API listening on http://localhost:${PORT}`);
});
