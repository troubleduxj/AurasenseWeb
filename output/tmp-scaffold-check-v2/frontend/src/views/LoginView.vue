<template>
  <div class="login-page">
    <h1>{{ projectName }} Login</h1>
    <form @submit.prevent="handleLogin">
      <input v-model="username" placeholder="Username" />
      <input v-model="password" type="password" placeholder="Password" />
      <button type="submit">Login</button>
    </form>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { useRouter } from "vue-router";

const projectName = "aurasenseweb-sample";
const username = ref("");
const password = ref("");
const router = useRouter();

function handleLogin() {
  // TODO: implement actual login
  router.push("/");
}
</script>

<style scoped>
.login-page {
  max-width: 400px;
  margin: 100px auto;
  text-align: center;
}
input {
  display: block;
  width: 100%;
  margin: 8px 0;
  padding: 8px;
}
</style>
