<template>
  <router-view />
</template>

<script setup lang="ts">
</script>

<style lang="scss">
@use '@/styles/variables.scss' as *;

html,
body,
#app {
  height: 100%;
  margin: 0;
  padding: 0;
  font-family: $font-family;
}
</style>
