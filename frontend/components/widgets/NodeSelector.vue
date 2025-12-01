<template>
  <div class="node-selector">
    <el-dropdown trigger="click"
                 @command="selectNode">
      <div class="node-selector-display">
        <span>{{ $t('Select a node') }}</span>
        <i class="el-icon-arrow-down el-icon--right"></i>
      </div>
      <template #dropdown>
        <el-dropdown-menu class="node-selector-dropdown">
          <el-dropdown-item
              v-for="n in nodes"
              :key="n.code"
              :command="n">
            <div class="node-name">
              <i :class="['icon', iconName(n.weather_station)]"></i>
              {{ n.name }}
            </div>
          </el-dropdown-item>
        </el-dropdown-menu>
      </template>
    </el-dropdown>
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
const nodes = computed(() => farmlandsStore.nodes);

const selectNode = (node) => {
  const route = router.resolve({
    name: node.weather_station ? 'climate' : 'sensors',
    params: {
      farmland: farmland.value.code,
      node: node.code
    }
  });
  router.push(route.location);
};

const iconName = (isWeatherStation) => {
  return isWeatherStation ? 'icon-weather-station-marker' : 'icon-node-marker';
};
</script>
