import { computed, reactive, ref } from "vue";

type MaybePromise<T> = Promise<T> | T;

export interface UseCrudDialogOptions<TEntity, TForm extends Record<string, unknown>, TId = string> {
  createEmptyForm: () => TForm;
  mapEntityToForm: (entity: TEntity) => TForm;
  getEntityId?: (entity: TEntity) => TId;
}

export interface CrudSubmitOptions<TResult, TId = string> {
  create: () => Promise<TResult>;
  update: (id: TId) => Promise<TResult>;
  onSuccess?: (result: TResult, mode: "create" | "update") => MaybePromise<void>;
  getSuccessMessage?: (result: TResult, mode: "create" | "update") => string;
  errorMessage?: string;
  keepDialogOpenOnSuccess?: boolean;
}

export function useCrudDialog<TEntity, TForm extends Record<string, unknown>, TId = string>(
  options: UseCrudDialogOptions<TEntity, TForm, TId>,
) {
  const loading = ref(true);
  const submitting = ref(false);
  const modalOpen = ref(false);
  const errorMessage = ref("");
  const submitError = ref("");
  const submitSuccess = ref("");
  const editingId = ref<TId | null>(null);
  const form = reactive(options.createEmptyForm()) as TForm;

  const isEditing = computed(() => editingId.value !== null);

  function getEntityId(entity: TEntity): TId {
    if (options.getEntityId) {
      return options.getEntityId(entity);
    }

    return (entity as { id: TId }).id;
  }

  function applyFormState(next: TForm) {
    Object.assign(form, next);
  }

  function clearPageError() {
    errorMessage.value = "";
  }

  function clearSubmitFeedback() {
    submitError.value = "";
    submitSuccess.value = "";
  }

  function resetForm() {
    applyFormState(options.createEmptyForm());
    submitError.value = "";
  }

  function closeModal() {
    modalOpen.value = false;
    editingId.value = null;
    resetForm();
  }

  function startCreate() {
    modalOpen.value = true;
    editingId.value = null;
    submitSuccess.value = "";
    resetForm();
  }

  function startEdit(entity: TEntity) {
    modalOpen.value = true;
    editingId.value = getEntityId(entity);
    clearSubmitFeedback();
    applyFormState(options.mapEntityToForm(entity));
  }

  async function runLoad(loader: () => Promise<void>, fallbackMessage = "加载数据失败。") {
    loading.value = true;
    errorMessage.value = "";

    try {
      await loader();
    } catch (error) {
      errorMessage.value = error instanceof Error ? error.message : fallbackMessage;
    } finally {
      loading.value = false;
    }
  }

  async function runSubmit<TResult>(submitOptions: CrudSubmitOptions<TResult, TId>) {
    submitting.value = true;
    clearSubmitFeedback();

    try {
      const mode = isEditing.value && editingId.value !== null ? "update" : "create";
      const result =
        mode === "update"
          ? await submitOptions.update(editingId.value as TId)
          : await submitOptions.create();

      if (submitOptions.onSuccess) {
        await submitOptions.onSuccess(result, mode);
      }

      if (!submitOptions.keepDialogOpenOnSuccess) {
        closeModal();
      }

      if (submitOptions.getSuccessMessage) {
        submitSuccess.value = submitOptions.getSuccessMessage(result, mode);
      }
    } catch (error) {
      submitError.value = error instanceof Error ? error.message : submitOptions.errorMessage ?? "保存失败。";
    } finally {
      submitting.value = false;
    }
  }

  return {
    loading,
    submitting,
    modalOpen,
    errorMessage,
    submitError,
    submitSuccess,
    editingId,
    isEditing,
    form,
    applyFormState,
    clearPageError,
    clearSubmitFeedback,
    resetForm,
    closeModal,
    startCreate,
    startEdit,
    runLoad,
    runSubmit,
  };
}
