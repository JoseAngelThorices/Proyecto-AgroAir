<template>
  <div class="farmland-selector-page">
    <div class="table-responsive" style="padding: 30px;background-color: white">
      <el-table :data="paginatedData" style="width: 100%" :height="tableHeight">
        <el-table-column prop="name" label="Nombre" />
        <el-table-column prop="description" label="Descripción" />
        <el-table-column label="Acciones">
          <template #default="{ row }">
            <div>
              <a :href="row.file" target="_blank">Abrir</a>
            </div>
          </template>
        </el-table-column>
      </el-table>

      <div style="padding-top:10px;float: right">
        <el-pagination
          :current-page="currentPage"
          @current-change="onPageChange"
          :page-size="perPage"
          :total="data.length"
          layout="prev, pager, next"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ElPagination, ElTable, ElTableColumn } from 'element-plus';
import { computed, onMounted, ref } from 'vue';
import DataService from '../../services/farmlands';
import { useFarmlandsStore } from '../../stores/farmlands';

const farmlandsStore = useFarmlandsStore();
const farmland = computed(() => farmlandsStore.selectedFarmland);

// State
const perPage = ref(10);
const tableHeight = ref('400px');
const data = ref([]);
const sortOrder = ref([
  {
    field: 'name',
    direction: 'asc'
  }
]);
const currentPage = ref(1);

// Computed
const paginatedData = computed(() => {
  const start = (currentPage.value - 1) * perPage.value;
  const end = currentPage.value * perPage.value;
  return data.value ? data.value.slice(start, end) : [];
});

// Methods
const onPageChange = (page) => {
  currentPage.value = page;
};

const editRow = (rowData) => {
  alert('You clicked edit on' + JSON.stringify(rowData));
};

// Lifecycle
onMounted(() => {
  if (!farmland.value || !farmland.value.code) return;
  DataService.getFarmlandReports(farmland.value.code)
    .then((response) => {
      data.value = response.data || [];
    })
    .catch((err) => {
      // Handle error silently as in original
    });
});
</script>
