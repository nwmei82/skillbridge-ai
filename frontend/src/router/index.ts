import { createRouter, createWebHistory } from "vue-router";

import MainLayout from "../layouts/MainLayout.vue";

import LoginView from "../views/LoginView.vue";
import RegisterView from "../views/RegisterView.vue";

import DashboardView from "../views/DashboardView.vue";
import WorkspaceView from "../views/WorkspaceView.vue";
import MatchingResultView from "../views/MatchingResultView.vue";
import SkillGapView from "../views/SkillGapView.vue";
import RoadmapView from "../views/RoadmapView.vue";

const router = createRouter({
  history: createWebHistory(),

  routes: [
    {
      path: "/login",
      name: "login",
      component: LoginView,
      meta: { guestOnly: true },
    },
    {
      path: "/register",
      name: "register",
      component: RegisterView,
      meta: { guestOnly: true },
    },
    {
      path: "/",
      component: MainLayout,
      redirect: "/dashboard",
      meta: { requiresAuth: true },

      children: [
        {
          path: "dashboard",
          name: "dashboard",
          component: DashboardView,
          meta: { title: "Dashboard" },
        },
        {
          path: "workspace",
          name: "workspace",
          component: WorkspaceView,
          meta: { title: "Workspace" },
        },
        {
          path: "matching",
          name: "matching",
          component: MatchingResultView,
          meta: { title: "Matching" },
        },
        {
          path: "skill-gap",
          name: "skill-gap",
          component: SkillGapView,
          meta: { title: "Skill Gap" },
        },
        {
          path: "roadmap",
          name: "roadmap",
          component: RoadmapView,
          meta: { title: "Learning Roadmap" },
        },
      ],
    },
  ],
});

router.beforeEach((to) => {
  const isAuthenticated = !!localStorage.getItem("access_token");

  if (to.meta.requiresAuth && !isAuthenticated) {
    return { name: "login" };
  }

  if (to.meta.guestOnly && isAuthenticated) {
    return { name: "dashboard" };
  }

  return true;
});

export default router;
