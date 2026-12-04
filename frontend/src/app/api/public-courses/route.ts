import { NextResponse } from "next/server";

export const dynamic = "force-dynamic";
export const revalidate = 0;

const COURSES_API = "https://ibrant-api.onrender.com/api/v1/courses?limit=100";

export async function GET() {
  try {
    const response = await fetch(COURSES_API, {
      cache: "no-store",
      headers: { Accept: "application/json" },
    });

    if (!response.ok) {
      return NextResponse.json(
        { detail: "The course database is temporarily unavailable." },
        { status: response.status },
      );
    }

    const courses: unknown = await response.json();
    if (!Array.isArray(courses)) {
      return NextResponse.json(
        { detail: "The course API returned an unexpected response." },
        { status: 502 },
      );
    }

    return NextResponse.json(courses, {
      headers: { "Cache-Control": "no-store, max-age=0" },
    });
  } catch {
    return NextResponse.json(
      { detail: "Could not connect to the course database." },
      { status: 502 },
    );
  }
}
