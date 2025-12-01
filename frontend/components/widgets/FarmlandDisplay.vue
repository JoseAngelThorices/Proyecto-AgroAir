<template>
  <div v-if="farmland"
       class="farmland-display">
    <div class="farmland-back">
      <router-link :to="{name: 'home'}">
        <i class="el-icon-back"></i>
      </router-link>
    </div>
    <div class="farmland-info">
      <div class="farmland-name">
        {{ farmland.name }}
      </div>
      <div class="farmland-description">
        {{ farmland.description }}
      </div>
    </div>
    <div class="farmland-menu">
      <el-dropdown trigger="click"
                   @command="selectFarmland">
        <i class="el-icon-more"></i>
        <template #dropdown>
          <el-dropdown-menu class="farmland-selector-dropdown">
            <el-dropdown-item
                v-for="f in farmlands"
                :key="f.code"
                :disabled="f.code === farmland.code"
                :command="f.code">
              <div class="title">{{ f.name }}</div>
              <div class="description">{{ f.description }}</div>
            </el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>
  </div>
</template>

<script setup>
import { ElDropdown, ElDropdownItem, ElDropdownMenu } from 'element-plus';
import { computed } from 'vue';
import { useRouter } from 'vue-router';
import { useFarmlandsStore } from '../../stores/farmlands.js';

const router = useRouter();
const farmlandsStore = useFarmlandsStore();

const farmland = computed(() => farmlandsStore.selectedFarmland);
const farmlands = computed(() => farmlandsStore.farmlands);

const selectFarmland = (farmlandCode) => {
  router.push({ name: 'farmland', params: { farmland: farmlandCode } });
};
</script>
