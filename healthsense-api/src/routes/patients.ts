import { Router } from "express";
import { PrismaClient } from "@prisma/client";
import { z } from "zod";
import { requireAuth } from "../middleware/auth.js";
import { computeRiskScore } from "../lib/risk.js";

const prisma = new PrismaClient();
export const patientsRouter = Router();

// List with pagination + search
patientsRouter.get("/", requireAuth, async (req, res) => {
  const q = String(req.query.q || "").trim();
  const take = Math.min(parseInt(String(req.query.limit || "20")), 100);
  const skip = Math.max(parseInt(String(req.query.offset || "0")), 0);

  const where = q
    ? { OR: [{ name: { contains: q, mode: "insensitive" } }, { patientId: { contains: q, mode: "insensitive" } }] }
    : {};

  const [rows, total] = await Promise.all([
    prisma.patient.findMany({ where, take, skip, orderBy: { createdAt: "desc" } }),
    prisma.patient.count({ where })
  ]);

  res.json({ total, rows });
});

// Detail
patientsRouter.get("/:id", requireAuth, async (req, res) => {
  const p = await prisma.patient.findUnique({ where: { id: req.params.id } });
  if (!p) return res.status(404).json({ error: "Not found" });
  res.json(p);
});

// Recompute & persist risk (optional button in UI could call this)
patientsRouter.post("/:id/recompute-risk", requireAuth, async (req, res) => {
  const p = await prisma.patient.findUnique({ where: { id: req.params.id } });
  if (!p) return res.status(404).json({ error: "Not found" });

  const risk = computeRiskScore({
    sbp: p.sbp ?? null, dbp: p.dbp ?? null, a1c: p.a1c ?? null, ldl: p.ldl ?? null,
    bmi: p.bmi ?? null, egfr: p.egfr ?? null, smoking: p.smoking ?? null, diagnoses: p.diagnoses ?? null
  });

  const updated = await prisma.patient.update({ where: { id: p.id }, data: { riskScore: risk } });
  res.json(updated);
});

// Recommendations (list)
patientsRouter.get("/:id/recommendations", requireAuth, async (req, res) => {
  const rows = await prisma.recommendation.findMany({
    where: { patientId: req.params.id },
    orderBy: { createdAt: "desc" }
  });
  res.json(rows);
});

// Actions (create + list)
const ActionSchema = z.object({
  action: z.string().min(2),
  priority: z.enum(["high", "medium", "low"]),
  due: z.string().transform((s) => new Date(s))
});

patientsRouter.get("/:id/actions", requireAuth, async (req, res) => {
  const rows = await prisma.action.findMany({
    where: { patientId: req.params.id },
    orderBy: { createdAt: "desc" }
  });
  res.json(rows);
});

patientsRouter.post("/:id/actions", requireAuth, async (req, res) => {
  const parsed = ActionSchema.safeParse(req.body);
  if (!parsed.success) return res.status(400).json({ error: "Invalid payload" });

  const patient = await prisma.patient.findUnique({ where: { id: req.params.id } });
  if (!patient) return res.status(404).json({ error: "Patient not found" });

  const row = await prisma.action.create({
    data: { patientId: patient.id, ...parsed.data }
  });
  res.status(201).json(row);
});

