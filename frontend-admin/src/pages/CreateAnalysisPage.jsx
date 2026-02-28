import { Form, Input, Select, Button, message, Spin } from 'antd'
import { ArrowLeftOutlined } from '@ant-design/icons'
import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { signatureApi, analysisApi } from '../api/client'

const LANGUAGES = [
  { label: 'C', value: 'c' },
  { label: 'C++', value: 'c++' },
  { label: 'Python', value: 'python' },
  { label: 'Java', value: 'java' },
  { label: 'C#', value: 'c#' },
  { label: 'Rust', value: 'rust' },
  { label: 'Perl', value: 'perl' },
]

export default function CreateAnalysisPage() {
  const navigate = useNavigate()
  const [loading, setLoading] = useState(false)
  const [sigFiles, setSigFiles] = useState([])
  const [sigLoading, setSigLoading] = useState(true)

  useEffect(() => {
    signatureApi.list(1, 100)
      .then((res) => setSigFiles(res.data.items))
      .finally(() => setSigLoading(false))
  }, [])

  const onFinish = async (values) => {
    setLoading(true)
    try {
      const res = await analysisApi.create(values)
      message.success('分析任务创建成功')
      navigate(`/analyses/${res.data.task.id}`)
    } catch {
      // handled by interceptor
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <div className="page-header" style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
        <Button icon={<ArrowLeftOutlined />} onClick={() => navigate('/analyses')}>返回</Button>
        <h2>新建分析任务</h2>
      </div>

      <div style={{ background: 'white', borderRadius: 12, padding: 32, maxWidth: 640, boxShadow: '0 2px 8px rgba(0,0,0,0.06)' }}>
        {sigLoading ? (
          <div style={{ textAlign: 'center', padding: 40 }}><Spin /></div>
        ) : (
          <Form layout="vertical" onFinish={onFinish} requiredMark="optional">
            <Form.Item name="name" label="任务名称" rules={[{ required: true, message: '请输入任务名称' }]}>
              <Input placeholder="例如：MbedTLS扫描 - 项目A" />
            </Form.Item>

            <Form.Item name="language" label="开发语言" rules={[{ required: true, message: '请选择语言' }]}>
              <Select options={LANGUAGES} placeholder="选择代码语言类型" />
            </Form.Item>

            <Form.Item
              name="code_path"
              label="代码路径"
              rules={[{ required: true, message: '请输入代码路径' }]}
              extra="容器内的绝对路径，例如 /app/scans/my-project"
            >
              <Input placeholder="/app/scans/my-project" />
            </Form.Item>

            <Form.Item
              name="signature_file_ids"
              label="特征文件"
              rules={[{ required: true, message: '请选择至少一个特征文件' }]}
            >
              <Select
                mode="multiple"
                placeholder="选择一个或多个YARA特征文件"
                options={sigFiles.map((s) => ({
                  label: `${s.name} (${s.function_count} 函数)`,
                  value: s.id,
                }))}
              />
            </Form.Item>

            <Form.Item>
              <Button type="primary" htmlType="submit" loading={loading} size="large" block>
                开始分析
              </Button>
            </Form.Item>
          </Form>
        )}
      </div>
    </div>
  )
}
