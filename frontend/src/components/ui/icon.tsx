import {
  Activity,
  Anchor,
  Brain,
  Briefcase,
  CloudRain,
  Flame,
  Gauge,
  HeartPulse,
  Home,
  Headphones,
  Layers,
  LifeBuoy,
  type LucideIcon,
  Moon,
  Pill,
  Repeat,
  Shield,
  Smile,
  Users,
  Utensils,
  Wind,
  Zap,
} from "lucide-react";

const ICONS: Record<string, LucideIcon> = {
  brain: Brain,
  wind: Wind,
  shield: Shield,
  "heart-pulse": HeartPulse,
  activity: Activity,
  zap: Zap,
  repeat: Repeat,
  layers: Layers,
  utensils: Utensils,
  anchor: Anchor,
  "cloud-rain": CloudRain,
  users: Users,
  home: Home,
  smile: Smile,
  headphones: Headphones,
  briefcase: Briefcase,
  moon: Moon,
  gauge: Gauge,
  flame: Flame,
  "life-buoy": LifeBuoy,
  pill: Pill,
};

export function ServiceIcon({ name, className }: { name: string; className?: string }) {
  const Icon = ICONS[name] ?? Brain;
  return <Icon className={className} />;
}
