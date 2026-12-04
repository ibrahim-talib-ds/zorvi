"use client";

/* eslint-disable @next/next/no-img-element */

import Link from "next/link";
import { useEffect, useState } from "react";
import {
  ArrowRight, ArrowUpRight, BookOpen, BrainCircuit, Check, Code2,
  Compass, GraduationCap, Layers3, Lightbulb, PackageOpen, ShieldCheck,
  Sparkles, Workflow, WandSparkles, MonitorPlay,
} from "lucide-react";
import { API_BASE } from "@/lib/api/client";
import { useAuth } from "@/lib/auth/AuthContext";

type Course = {
  id: string;
  title: string;
  slug: string;
  short_description?: string | null;
  cover_image_url?: string | null;
  thumbnail_url?: string | null;
  difficulty?: string | null;
  estimated_hours?: number | null;
  technologies?: string[] | null;
  is_featured?: boolean;
  status?: string;
};

function extractCourses(payload: unknown): Course[] {
  if (Array.isArray(payload)) return payload as Course[];
  if (!payload || typeof payload !== "object") return [];
  const data = payload as Record<string, unknown>;
  for (const key of ["courses", "items", "results", "data"]) {
    if (Array.isArray(data[key])) return data[key] as Course[];
  }
  return [];
}

const categories = [
  { name: "Programming", description: "Build strong foundations", icon: Code2 },
  { name: "Web development", description: "Create for the web", icon: MonitorPlay },
  { name: "Data science", description: "Turn data into insight", icon: Workflow },
  { name: "Artificial intelligence", description: "Understand intelligent systems", icon: BrainCircuit },
  { name: "Cybersecurity", description: "Learn to build securely", icon: ShieldCheck },
  { name: "Digital skills", description: "Grow your toolkit", icon: Lightbulb },
];

const experiences = [
  { number: "01", name: "Academy", title: "Learn with direction.", description: "Follow structured courses, understand the fundamentals, and build skills one lesson at a time.", href: "/courses", icon: BookOpen, tone: "violet", points: ["Structured courses", "Clear lesson paths", "Practical knowledge"] },
  { number: "02", name: "Build", title: "Put knowledge to work.", description: "Move from understanding an idea to exploring it, practising it, and making something useful.", href: "/build", icon: WandSparkles, tone: "blue", points: ["A focused workspace", "Hands-on practice", "Room to experiment"] },
  { number: "03", name: "Marketplace", title: "Find useful resources.", description: "Discover digital products and resources, with the details you need to make an informed choice.", href: "/marketplace", icon: PackageOpen, tone: "green", points: ["Digital products", "Useful resources", "Clear listing details"] },
];

function CourseCard({ course }: { course: Course }) {
  const image = course.cover_image_url || course.thumbnail_url;
  return (
    <Link href={"/courses/" + course.slug} className="ih-course-card">
      <div className="ih-course-art">
        {image ? <img src={image} alt="" loading="lazy" /> : <div className="ih-course-placeholder"><GraduationCap size={30} /></div>}
        {course.is_featured && <span className="ih-featured-label">Featured</span>}
      </div>
      <div className="ih-course-content">
        <div className="ih-course-meta">
          {course.difficulty && <span>{course.difficulty}</span>}
          {typeof course.estimated_hours === "number" && course.estimated_hours > 0 && <span>{course.estimated_hours} hours</span>}
        </div>
        <h3>{course.title}</h3>
        <p>{course.short_description || "Explore the course overview, topics, and learning details."}</p>
        {course.technologies?.length ? <div className="ih-course-tags">{course.technologies.slice(0, 3).map((tag) => <span key={tag}>{tag}</span>)}</div> : null}
        <span className="ih-course-link">View course <ArrowUpRight size={15} /></span>
      </div>
    </Link>
  );
}

export function Homepage() {
  const { user, isAuthenticated, isLoading } = useAuth();
  const [courses, setCourses] = useState<Course[]>([]);
  const [coursesLoading, setCoursesLoading] = useState(true);
  const dashboardHref = user?.roles?.some((role) => role.name === "admin" || role.name === "super_admin") ? "/admin" : "/account";

  useEffect(() => {
    const controller = new AbortController();
    async function load() {
      try {
        const response = await fetch(API_BASE + "/courses?limit=6", { headers: { Accept: "application/json" }, cache: "no-store", signal: controller.signal });
        if (!response.ok) throw new Error("Catalogue unavailable");
        const items = extractCourses(await response.json())
          .filter((course) => course.status === undefined || course.status === "published")
          .filter((course) => Boolean(course.slug));
        items.sort((a, b) => Number(Boolean(b.is_featured)) - Number(Boolean(a.is_featured)));
        setCourses(items.slice(0, 3));
      } catch {
        if (!controller.signal.aborted) setCourses([]);
      } finally {
        if (!controller.signal.aborted) setCoursesLoading(false);
      }
    }
    void load();
    return () => controller.abort();
  }, []);

  return (
    <div className="ih-home">
      <section className="ih-hero">
        <div className="ih-hero-glow ih-glow-one" aria-hidden="true" />
        <div className="ih-hero-glow ih-glow-two" aria-hidden="true" />
        <div className="ih-hero-inner">
          <div className="ih-hero-copy">
            <div className="ih-eyebrow"><span className="ih-eyebrow-dot" /> A digital platform for learning and creation</div>
            <h1>Make your next move <span>with confidence.</span></h1>
            <p className="ih-hero-description">Learn technology, turn knowledge into practical skills, and discover resources that help you move forward — all in one connected place.</p>
            <div className="ih-hero-actions">
              <Link href="/courses" className="ih-button ih-button-primary">Explore the Academy <ArrowRight size={17} /></Link>
              {!isLoading && isAuthenticated ? (
                <Link href={dashboardHref} className="ih-button ih-button-secondary"><Compass size={17} /> Continue to your dashboard</Link>
              ) : (
                <Link href="/register" className="ih-button ih-button-secondary">Create your free account <ArrowUpRight size={16} /></Link>
              )}
            </div>
            <div className="ih-hero-assurances">
              <span><Check size={15} /> Learn at your pace</span>
              <span><Check size={15} /> Practise as you go</span>
              <span><Check size={15} /> Keep your progress together</span>
            </div>
          </div>

          <div className="ih-hero-visual" aria-label="Preview of the ibrant platform">
            <div className="ih-visual-frame">
              <div className="ih-visual-topbar">
                <div className="ih-window-dots"><i /><i /><i /></div>
                <span>YOUR SPACE TO GROW</span>
                <span className="ih-live-indicator"><i /> ibrant</span>
              </div>
              <div className="ih-visual-body">
                <aside className="ih-visual-sidebar">
                  <div className="ih-mini-brand"><span className="ih-mini-brand-icon"><Sparkles size={15} /></span><b>ibrant</b></div>
                  <small>WORKSPACE</small>
                  <div className="ih-mini-nav active"><Compass size={14} /> Overview</div>
                  <div className="ih-mini-nav"><BookOpen size={14} /> Academy</div>
                  <div className="ih-mini-nav"><WandSparkles size={14} /> Build</div>
                  <div className="ih-mini-nav"><PackageOpen size={14} /> Marketplace</div>
                  <div className="ih-mini-sidebar-note"><Lightbulb size={16} /><b>Keep exploring</b><span>Small steps add up.</span></div>
                </aside>
                <div className="ih-visual-main">
                  <div className="ih-visual-heading"><div><small>YOUR NEXT STEP</small><h2>What will you explore today?</h2><p>Choose a direction. Make it yours.</p></div><span className="ih-sparkle-tile"><Sparkles size={19} /></span></div>
                  <div className="ih-visual-feature">
                    <div><small>01 / ACADEMY</small><b>Learn something new.</b><span>Structured courses and practical lessons.</span></div>
                    <span className="ih-visual-feature-icon"><GraduationCap size={25} /></span>
                  </div>
                  <div className="ih-visual-tiles">
                    <div><span className="ih-tile-icon blue"><WandSparkles size={18} /></span><b>Build</b><small>Put ideas into practice.</small></div>
                    <div><span className="ih-tile-icon green"><PackageOpen size={18} /></span><b>Marketplace</b><small>Discover useful resources.</small></div>
                  </div>
                  <div className="ih-visual-bottom"><span>Learn. Create. Launch.</span><span>One connected platform</span></div>
                </div>
              </div>
            </div>
            <div className="ih-floating-note"><span><Layers3 size={18} /></span><div><b>One connected experience</b><small>Learn · Create · Discover</small></div></div>
          </div>
        </div>
        <div className="ih-hero-bottomline"><span>BUILT FOR CURIOUS MINDS</span><span>FROM FIRST STEPS TO PRACTICAL SKILLS</span><span>ONE PLACE TO KEEP MOVING</span></div>
      </section>

      <section className="ih-section ih-platform-section" id="platform">
        <div className="ih-container">
          <div className="ih-section-heading">
            <span className="ih-kicker">THE ibrant PLATFORM</span>
            <h2>Three ways to move <span>forward.</span></h2>
            <p>Start with learning. Apply what you know. Find the resources that help you go further.</p>
          </div>
          <div className="ih-experience-grid">
            {experiences.map(({ number, name, title, description, href, icon: Icon, tone, points }) => (
              <article className={"ih-experience-card " + tone} key={name}>
                <div className="ih-experience-card-top"><span>{number} / 03</span><span className="ih-experience-icon"><Icon size={20} /></span></div>
                <h3>{title}</h3><p>{description}</p>
                <ul>{points.map((point) => <li key={point}><Check size={14} />{point}</li>)}</ul>
                <Link href={href}>Explore {name} <ArrowRight size={16} /></Link>
              </article>
            ))}
          </div>
        </div>
      </section>

      <section className="ih-section ih-academy-section" id="academy">
        <div className="ih-container">
          <div className="ih-section-heading ih-heading-row">
            <div><span className="ih-kicker">LEARN WITH PURPOSE</span><h2>Build skills that <span>open doors.</span></h2><p>Explore topics, find a course, and learn one useful thing at a time.</p></div>
            <Link href="/courses" className="ih-text-link">Browse all courses <ArrowRight size={16} /></Link>
          </div>
          <div className="ih-category-grid">
            {categories.map(({ name, description, icon: Icon }) => <Link href="/courses" key={name} className="ih-category"><span><Icon size={19} /></span><b>{name}</b><small>{description}</small><ArrowUpRight className="ih-category-arrow" size={15} /></Link>)}
          </div>
          <div className="ih-course-heading"><div><span className="ih-kicker">THE COURSE CATALOGUE</span><h3>Start with a course.</h3></div><p>Published courses from the live ibrant catalogue.</p></div>
          {coursesLoading ? (
            <div className="ih-course-grid">{[1, 2, 3].map((n) => <div className="ih-course-skeleton" key={n}><span /><i /><b /></div>)}</div>
          ) : courses.length ? (
            <div className="ih-course-grid">{courses.map((course) => <CourseCard key={course.id} course={course} />)}</div>
          ) : (
            <div className="ih-empty-courses"><div><BookOpen size={22} /><b>Explore the full Academy</b><span>Browse available courses and see the latest published learning experiences.</span></div><Link href="/courses" className="ih-button ih-button-primary">Browse courses <ArrowRight size={16} /></Link></div>
          )}
        </div>
      </section>

      <section className="ih-section ih-method-section">
        <div className="ih-container ih-method-layout">
          <div className="ih-method-intro"><span className="ih-kicker">A SIMPLE WAY FORWARD</span><h2>Curiosity is a good <span>place to start.</span></h2><p>You do not need to have everything figured out. Choose what interests you and let your next step become clearer as you go.</p><Link href="/about" className="ih-text-link">Get to know ibrant <ArrowRight size={16} /></Link></div>
          <div className="ih-method-steps">
            <article><span>01</span><div><b>Explore</b><p>Find a topic, course, or resource that interests you.</p></div><Compass size={20} /></article>
            <article><span>02</span><div><b>Learn</b><p>Build understanding through clear, structured lessons.</p></div><BookOpen size={20} /></article>
            <article><span>03</span><div><b>Create</b><p>Put ideas into practice and experiment as you learn.</p></div><WandSparkles size={20} /></article>
            <article><span>04</span><div><b>Keep growing</b><p>Return to your work and continue from where you left off.</p></div><ArrowUpRight size={20} /></article>
          </div>
        </div>
      </section>

      <section className="ih-cta-section">
        <div className="ih-cta-card">
          <div className="ih-cta-glow" aria-hidden="true" />
          <div className="ih-cta-copy"><span className="ih-kicker">YOUR NEXT STEP STARTS HERE</span><h2>Make room for what <span>you can become.</span></h2><p>Explore ibrant, find your direction, and start building skills that matter.</p></div>
          <div className="ih-cta-actions">
            <Link href="/courses" className="ih-button ih-button-primary">Explore ibrant <ArrowRight size={17} /></Link>
            {!isLoading && isAuthenticated ? <Link href={dashboardHref} className="ih-cta-secondary">Go to your dashboard <ArrowUpRight size={15} /></Link> : <Link href="/register" className="ih-cta-secondary">Create an account <ArrowUpRight size={15} /></Link>}
          </div>
        </div>
      </section>
    </div>
  );
}
