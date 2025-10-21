import "dotenv/config";
import { PrismaClient } from "@prisma/client";

const prisma = new PrismaClient();

async function main() {
  // Seed a demo user
  await prisma.user.upsert({
    where: { email: "demo@clinic.org" },
    update: { name: "Demo User", lastLoginAt: new Date() },
    create: { email: "demo@clinic.org", name: "Demo User" }
  });

  // Seed some patients
  const patients = [
    { firstName: "Alice", lastName: "Nguyen", dob: "1982-05-20" },
    { firstName: "Brian", lastName: "Lopez", dob: "1975-11-02" },
    { firstName: "Chandra", lastName: "Patel", dob: "1990-01-15" }
  ];

  for (const p of patients) {
    await prisma.patient.upsert({
      where: { firstName_lastName_dob: { firstName: p.firstName, lastName: p.lastName, dob: p.dob ?? null } },
      update: {},
      create: p
    });
  }

  console.log("✅ Seed complete");
}

main()
  .catch((e) => {
    console.error(e);
    process.exit(1);
  })
  .finally(async () => {
    await prisma.$disconnect();
  });
