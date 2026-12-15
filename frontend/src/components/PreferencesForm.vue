<script setup lang="ts">
/** Interests + followed clubs, saved to the local profile. Used by onboarding and the profile page. */
import { computed, reactive, ref } from "vue";
import Icon from "./Icon.vue";
import FormStatus from "./FormStatus.vue";
import { orgTypeLabel } from "@/services/display";
import { MIN_INTERESTS } from "@/services/profile";
import { useCatalogStore } from "@/stores/catalog";
import { useProfileStore } from "@/stores/profile";

const props = withDefaults(defineProps<{ submitLabel: string; showClubs?: boolean; onboarding?: boolean }>(), {
  showClubs: true,
  onboarding: false,
});
const emit = defineEmits<{ saved: [] }>();

const catalog = useCatalogStore();
const profile = useProfileStore();
const form = reactive({ interests: [...profile.interests], follows: [...profile.followedOrgIds] });
const error = ref("");
const ok = ref("");
const clubs = computed(() => [...catalog.organisations].sort((a, b) => b.upcomingCount - a.upcomingCount));

function submit() {
  error.value = ok.value = "";
  if (form.interests.length < MIN_INTERESTS) {
    error.value = `Pick at least ${MIN_INTERESTS} interests so we can tune your feed.`;
    return;
  }
  if (props.onboarding) profile.completeOnboarding(form.interests, form.follows);
  else {
    profile.setInterests(form.interests);
    if (props.showClubs) profile.setFollows(form.follows);
    ok.value = "Saved on this device.";
  }
  emit("saved");
}
</script>

<template>
  <form class="stack gap-24" @submit.prevent="submit">
    <section id="interests" class="stack gap-12">
      <div class="chips">
        <label v-for="c in catalog.categories" :key="c.slug" class="chip" style="position: relative" :title="c.description ?? ''">
          <input v-model="form.interests" type="checkbox" :value="c.slug" />
          <span class="tick"><Icon name="check" :size="15" :stroke="2.4" /></span>
          {{ c.name }}
        </label>
      </div>
    </section>

    <section v-if="showClubs" class="stack gap-12">
      <div>
        <span class="mono">Clubs</span>
        <h3 class="h2" style="margin-top: 4px">Follow a few clubs</h3>
        <p class="muted" style="margin: 4px 0 0">Events from clubs you follow get a boost in your feed.</p>
      </div>
      <div class="chips">
        <label v-for="o in clubs" :key="o.id" class="chip soft" style="position: relative" :title="o.description ?? ''">
          <input v-model="form.follows" type="checkbox" :value="o.id" />
          <span class="tick"><Icon name="check" :size="15" :stroke="2.4" /></span>
          {{ o.name }}
          <span class="n">{{ orgTypeLabel(o.type) }}</span>
        </label>
      </div>
    </section>

    <p class="faint" style="font-size: 13px; margin: 0">
      Stored only on this device. The server sees your interests when it ranks the feed and keeps nothing.
    </p>
    <FormStatus :error="error" :ok="ok" />
    <div class="sticky-cta">
      <button class="btn btn-primary btn-lg btn-block">{{ submitLabel }} <Icon name="arrow-r" /></button>
    </div>
  </form>
</template>
